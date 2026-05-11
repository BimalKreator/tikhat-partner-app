
import os

path = r"d:\new office\cuttack\Tikhat-Partner_App\frontend\src\pages\admin\AdminWithdrawals.js"
with open(path, "r", encoding='utf-8') as f:
    lines = f.readlines()

# Part 1: Start to end of EmbedActiveUsersTab
# Find the line "// Main AdminWithdrawals Component with Tabs" (the first one, inserted by me)
idx_main_start = -1
for i, line in enumerate(lines):
    if "// Main AdminWithdrawals Component with Tabs" in line:
        idx_main_start = i
        break

if idx_main_start == -1:
    print("Could not find start of Main AdminWithdrawals")
    # Backup plan: Look for export default AdminWithdrawals and grab before?
    # No, stick to plan.
    exit(1)

part1 = lines[:idx_main_start]

# Part 2: Start of WithdrawalsTab
# Find "// Component for Withdrawals Tab"
idx_withdrawals_start = -1
for i, line in enumerate(lines):
    if "// Component for Withdrawals Tab" in line:
        idx_withdrawals_start = i
        break

if idx_withdrawals_start == -1:
    print("Could not find start of WithdrawalsTab")
    exit(1)

# Part 3: End of LockInRequestsTab / Start of UserWithdrawalSettingsTab
# Find "// Component for User Withdrawal Settings Tab"
idx_settings_start = -1
for i, line in enumerate(lines):
    if "// Component for User Withdrawal Settings Tab" in line:
        idx_settings_start = i
        break

if idx_settings_start == -1:
    print("Could not find start of UserWithdrawalSettingsTab")
    exit(1)

part2 = lines[idx_withdrawals_start:idx_settings_start]

# New AdminWithdrawals Component
new_component = """
// Main AdminWithdrawals Component with Tabs
const AdminWithdrawals = () => {
  const [activeTab, setActiveTab] = useState("withdrawals");

  const tabs = [
    {
      id: "withdrawals",
      label: "Withdrawal Requests",
      icon: ArrowUpRight,
      component: WithdrawalsTab
    },
    {
      id: "lockin",
      label: "Lock-in Period Requests",
      icon: Calendar,
      component: LockInRequestsTab
    },
    {
      id: "userSettings",
      label: "User Withdrawal Settings",
      icon: Users,
      component: EmbedActiveUsersTab
    }
  ];

  const ActiveComponent = tabs.find(tab => tab.id === activeTab)?.component;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-heading font-bold text-gray-900">
            Admin Dashboard
          </h1>
          <p className="text-gray-600 mt-1">Manage withdrawal and earnings settings</p>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 -mx-4 px-4 sm:mx-0 sm:px-0">
          <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide -mx-4 px-4 sm:mx-0 sm:px-0 sm:overflow-visible">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-6 py-3 rounded-lg text-sm font-semibold transition-all whitespace-nowrap min-w-fit ${isActive
                    ? "bg-primary text-white shadow-lg shadow-primary/20 scale-105"
                    : "bg-surface text-gray-600 hover:bg-gray-100 border border-gray-100"
                    }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Active Tab Content */}
        <div className="mt-6">
          {ActiveComponent && <ActiveComponent />}
        </div>
      </div>
    </Layout>
  );
};

export default AdminWithdrawals;
"""

new_content = "".join(part1) + "".join(part2) + new_component

print(f"Writing {len(new_content)} characters to file...")
with open(path, "w", encoding='utf-8') as f:
    f.write(new_content)
print("Done.")
