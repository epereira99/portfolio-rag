from portfolio_rag.tracing import PUBLIC_EMAIL, mask


def test_visitor_emails_and_phone_numbers_are_masked():
    assert mask(data="mail me at jane.doe@acme.se or +46 70 123 45 67") == "mail me at [email] or [phone]"


def test_public_contact_email_dates_and_scores_are_kept():
    text = f"Reach me at {PUBLIC_EMAIL}. 2017/2018 season, F1 0.91, October 2017 to July 2022."
    assert mask(data=text) == text


def test_nested_messages_are_masked():
    data = [{"role": "user", "content": "call 0701234567"}]
    assert mask(data=data) == [{"role": "user", "content": "call [phone]"}]
