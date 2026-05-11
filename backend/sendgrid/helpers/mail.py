class _Address:
    def __init__(self, email: str, name: str | None = None):
        self.email = email
        self.name = name

    def to_dict(self) -> dict:
        if self.name:
            return {"email": self.email, "name": self.name}
        return {"email": self.email}


class Email(_Address):
    pass


class To(_Address):
    pass


class Content:
    def __init__(self, mime_type: str, value: str):
        self.mime_type = mime_type
        self.value = value


class FileContent(str):
    pass


class FileName(str):
    pass


class FileType(str):
    pass


class Disposition(str):
    pass


class Attachment:
    def __init__(
        self,
        file_content: FileContent,
        file_type: FileType | str,
        file_name: FileName | str,
        disposition: Disposition | str = "attachment"
    ):
        self.file_content = str(file_content)
        self.file_type = str(file_type)
        self.file_name = str(file_name)
        self.disposition = str(disposition)

    def to_dict(self) -> dict:
        return {
            "content": self.file_content,
            "type": self.file_type,
            "name": self.file_name,
            "disposition": self.disposition
        }


class Mail:
    def __init__(
        self,
        from_email=None,
        to_emails=None,
        subject: str = "",
        html_content: str | None = None,
        plain_text_content: str | None = None
    ):
        self.from_email = _normalize_from_email(from_email)
        self.to_emails = _normalize_to_emails(to_emails)
        self.subject = subject
        self.html_content = html_content
        self.plain_text_content = plain_text_content
        self.attachment = None

    def get(self) -> dict:
        payload = {
            "from": self.from_email,
            "to": self.to_emails,
            "subject": self.subject
        }

        if self.html_content is not None:
            payload["htmlContent"] = self.html_content
        elif self.plain_text_content is not None:
            payload["htmlContent"] = self.plain_text_content

        if self.attachment is not None:
            if isinstance(self.attachment, list):
                payload["attachment"] = [
                    att.to_dict() if hasattr(att, "to_dict") else att
                    for att in self.attachment
                ]
            else:
                payload["attachment"] = [
                    self.attachment.to_dict() if hasattr(self.attachment, "to_dict") else self.attachment
                ]
        return payload


def _normalize_from_email(from_email) -> dict:
    if isinstance(from_email, str):
        email = from_email
        name = None
        if "<" in from_email and ">" in from_email:
            name_part, email_part = from_email.split("<", 1)
            name = name_part.strip().strip('"')
            email = email_part.replace(">", "").strip()
        if name:
            return {"email": email, "name": name}
        return {"email": email}

    if hasattr(from_email, "to_dict"):
        return from_email.to_dict()

    if isinstance(from_email, dict):
        return from_email

    return {"email": "partner@tikhat.in", "name": "Tikhat Foods"}


def _normalize_to_emails(to_emails) -> list:
    if to_emails is None:
        return []

    if isinstance(to_emails, str):
        return [{"email": to_emails}]

    if hasattr(to_emails, "to_dict"):
        return [to_emails.to_dict()]

    if isinstance(to_emails, list):
        normalized = []
        for item in to_emails:
            if isinstance(item, str):
                normalized.append({"email": item})
            elif hasattr(item, "to_dict"):
                normalized.append(item.to_dict())
            elif isinstance(item, dict):
                normalized.append(item)
        return normalized

    if isinstance(to_emails, dict):
        return [to_emails]

    return []

