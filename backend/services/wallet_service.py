from datetime import datetime, timezone
from config.config import db
from typing import Optional
from services.notification_service import notification_manager

# Standard earning percentages per plan tier
STANDARD_PERCENTAGES = {4.0, 8.0}
PLAN_TO_PERCENTAGE = {
    "Prime": 4.0,
    "Premium": 8.0,
}


async def determine_plan_id_for_capital(capital_balance: float) -> Optional[str]:
    """
    Given capital_balance, return plan.id or None:
    - capital >= Premium.minDeposit -> Premium
    - else if capital >= Prime.minDeposit -> Prime
    - else -> None (No Plan)
    """
    plans_cursor = db.plans.find({})
    plans = await plans_cursor.to_list(length=10)

    prime = next((p for p in plans if p.get("name") == "Prime"), None)
    premium = next((p for p in plans if p.get("name") == "Premium"), None)

    if premium and capital_balance >= float(premium.get("minDeposit", 0)):
        return premium["id"]

    if prime and capital_balance >= float(prime.get("minDeposit", 0)):
        return prime["id"]

    return None


async def recalc_and_update_wallet_plan(user_id: str) -> None:
    """
    Load wallet for user, recalc planId based on capitalBalance, update if changed.
    Also auto-syncs earningPercentage:
      - Standard user (4% or 8% or None) → auto-update to new tier's rate
      - Custom user (anything else) → keep custom %, notify admins
    """
    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        return

    capital_balance = float(wallet.get("capitalBalance", 0.0))
    new_plan_id = await determine_plan_id_for_capital(capital_balance)

    old_plan_id = wallet.get("planId")

    # If no change → skip
    if old_plan_id == new_plan_id:
        return

    # ── Determine old and new plan names ─────────────────────
    old_plan_status = "No Plan"
    if old_plan_id:
        old_plan_doc = await db.plans.find_one({"id": old_plan_id})
        old_plan_status = old_plan_doc["name"] if old_plan_doc else "No Plan"

    new_plan_status = "No Plan"
    if new_plan_id:
        new_plan_doc = await db.plans.find_one({"id": new_plan_id})
        new_plan_status = new_plan_doc["name"] if new_plan_doc else "No Plan"

    print(f"📋 Plan tier change for user {user_id}: {old_plan_status} → {new_plan_status}")

    # ── Update wallet planId ─────────────────────────────────
    await db.wallets.update_one(
        {"userId": user_id},
        {
            "$set": {
                "planId": new_plan_id,
                "updatedAt": datetime.now(timezone.utc),
            }
        },
    )

    # ── Update user planStatus ───────────────────────────────
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"planStatus": new_plan_status}},
    )

    # ── Auto-sync earningPercentage ──────────────────────────
    user = await db.users.find_one({"id": user_id})
    if not user:
        return

    current_pct = user.get("earningPercentage")
    is_custom = current_pct is not None and current_pct not in STANDARD_PERCENTAGES

    new_standard_pct = PLAN_TO_PERCENTAGE.get(new_plan_status)

    if is_custom:
        # Custom % user → DON'T override, notify admins instead
        print(f"⚠️  User {user_id} has custom earningPercentage={current_pct}%, notifying admins")
        await _notify_admins_custom_user_tier_change(
            user=user,
            old_tier=old_plan_status,
            new_tier=new_plan_status,
            custom_pct=current_pct,
            capital_balance=capital_balance,
        )
    else:
        # Standard user → auto-update earningPercentage to the new tier's rate
        if new_standard_pct is not None:
            await db.users.update_one(
                {"id": user_id},
                {
                    "$set": {
                        "earningPercentage": new_standard_pct,
                        "updatedAt": datetime.now(timezone.utc),
                    }
                },
            )
            print(f"✅ Auto-synced earningPercentage to {new_standard_pct}% for user {user_id}")
        else:
            # No Plan → clear earningPercentage
            await db.users.update_one(
                {"id": user_id},
                {
                    "$set": {
                        "earningPercentage": None,
                        "updatedAt": datetime.now(timezone.utc),
                    }
                },
            )
            print(f"ℹ️  Cleared earningPercentage for user {user_id} (No Plan)")


async def _notify_admins_custom_user_tier_change(
    user: dict,
    old_tier: str,
    new_tier: str,
    custom_pct: float,
    capital_balance: float,
) -> None:
    """Send notification + email to all admins about a custom-% user changing tier."""
    user_name = user.get("name", "Unknown")
    user_email = user.get("email", "N/A")
    user_phone = user.get("phone", "N/A")
    user_id = user.get("id")

    body = (
        f"{user_name} ({user_email}) changed from {old_tier} → {new_tier}. "
        f"Custom earning: {custom_pct}%. Capital: ₹{capital_balance:,.2f}. "
        f"Please review and update if needed."
    )

    try:
        admins = await db.users.find({"role": "admin"}).to_list(50)
        for admin in admins:
            admin_id = admin.get("id") or str(admin.get("_id"))
            await notification_manager.notify_user(
                user_id=admin_id,
                title="⚠️ Custom-% User Tier Changed",
                body=body,
                type="system",
                link="/admin/earnings/activeusers",
            )
        print(f"📧 Notified {len(admins)} admins about custom-% user tier change")
    except Exception as e:
        print(f"❌ Failed to notify admins about custom-% user: {e}")

    # Also send email to admins
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail
        import os

        api_key = os.getenv("SENDGRID_API_KEY")
        from_email = os.getenv("SENDGRID_FROM_EMAIL")

        if api_key and from_email:
            for admin in admins:
                admin_email = admin.get("email")
                if not admin_email:
                    continue

                html = f"""
                <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;">
                    <h2 style="color:#d97706;">⚠️ Custom Earning User — Plan Tier Changed</h2>
                    <table style="width:100%;border-collapse:collapse;margin-top:16px;">
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">User</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;">{user_name}</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">Email</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;">{user_email}</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">Phone</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;">{user_phone}</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">Old Tier</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;">{old_tier}</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">New Tier</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;color:#059669;font-weight:600;">{new_tier}</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">Custom Earning %</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;color:#dc2626;font-weight:600;">{custom_pct}%</td></tr>
                        <tr><td style="padding:8px;border:1px solid #e5e7eb;font-weight:600;">Capital Balance</td>
                            <td style="padding:8px;border:1px solid #e5e7eb;">₹{capital_balance:,.2f}</td></tr>
                    </table>
                    <p style="margin-top:16px;color:#6b7280;font-size:14px;">
                        This user has a custom earning percentage. Please review if it should be updated after the tier change.
                    </p>
                </div>
                """

                message = Mail(
                    from_email=from_email,
                    to_emails=admin_email,
                    subject=f"⚠️ Custom-% User Tier Change: {user_name} ({old_tier} → {new_tier})",
                    html_content=html,
                )
                sg = SendGridAPIClient(api_key)
                sg.send(message)

            print(f"📧 Sent emails to admins about custom-% user tier change")
    except Exception as e:
        print(f"❌ Failed to send admin emails: {e}")
