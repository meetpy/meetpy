import pytest
import re
from meetups.admin import TalkAdminForm
from tests.factories import TalkProposalFactory, TalkFactory, SpeakerFactory

@pytest.mark.django_db
def test_if_proposal_is_included_on_the_talk_admin_page(admin_client, db):

    talk_proposal = TalkProposalFactory(talk=TalkFactory())
    response = admin_client.get(f'/admin/meetups/talk/{talk_proposal.id}/change/')
    content = response.content.decode("utf-8")
    assert response.status_code == 200
    assert str(talk_proposal.date_submitted) in content
    assert talk_proposal.message in content


@pytest.mark.django_db
def test_proposal_duration_is_editable_and_persisted_on_the_talk_admin_page(admin_client):
    talk_proposal = TalkProposalFactory(talk=TalkFactory(), duration=30)
    speaker = SpeakerFactory()
    talk_proposal.talk.speakers.add(speaker)

    change_url = f'/admin/meetups/talk/{talk_proposal.talk_id}/change/'
    response = admin_client.get(change_url)

    assert response.status_code == 200
    assert 'name="proposal_duration" value="30"' in response.content.decode("utf-8")
    assert "proposal-0-duration" not in response.content.decode("utf-8")

    response = admin_client.post(change_url, {
        "title": talk_proposal.talk.title,
        "description": talk_proposal.talk.description,
        "speakers": [speaker.pk],
        "meetup": "",
        "order": talk_proposal.talk.order,
        "slides_file": "",
        "slides_url": "",
        "video_url": "",
        "language": talk_proposal.talk.language,
        "without_owner": "",
        "proposal_duration": "45",
    }, follow=False)

    assert response.status_code == 302
    talk_proposal.refresh_from_db()
    assert talk_proposal.duration == 45


@pytest.mark.django_db
@pytest.mark.parametrize("with_proposal", [True, False])
def test_absent_proposal_duration_is_safe_on_the_talk_admin_page(
    admin_client, with_proposal
):
    talk = TalkFactory()
    if with_proposal:
        TalkProposalFactory(talk=talk, duration=None)

    response = admin_client.get(f'/admin/meetups/talk/{talk.id}/change/')

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    proposal_duration_input = next(
        input_tag
        for input_tag in re.findall(r"<input\b[^>]*>", content)
        if re.search(r'\bname=["\']proposal_duration["\']', input_tag)
    )
    if with_proposal:
        assert not re.search(r'\bvalue=["\']', proposal_duration_input)
        assert not re.search(r"\bdisabled(?:\s|=|>)", proposal_duration_input)
    else:
        assert not re.search(r'\bvalue=["\']', proposal_duration_input)
        assert re.search(r"\bdisabled(?:\s|=|>)", proposal_duration_input)

    if with_proposal:
        speaker = SpeakerFactory()
        response = admin_client.post(
            f'/admin/meetups/talk/{talk.id}/change/',
            {
                "title": talk.title,
                "description": talk.description,
                "speakers": [speaker.pk],
                "meetup": "",
                "order": talk.order or 1,
                "slides_file": "",
                "slides_url": "",
                "video_url": "",
                "language": talk.language,
                "without_owner": "",
                "proposal_duration": "",
            },
        )
        assert response.status_code == 302
        talk.proposal.refresh_from_db()
        assert talk.proposal.duration is None


@pytest.mark.django_db
def test_proposal_duration_is_optional_and_has_minimum():
    talk = TalkFactory()
    TalkProposalFactory(talk=talk)
    speaker = SpeakerFactory()
    form = TalkAdminForm(instance=talk)

    assert form.fields["proposal_duration"].required is False
    assert form.fields["proposal_duration"].min_value == 15

    form = TalkAdminForm(
        data={
            "title": talk.title,
            "description": talk.description,
            "speakers": [speaker.pk],
            "meetup": "",
            "order": talk.order or 1,
            "slides_file": "",
            "slides_url": "",
            "video_url": "",
            "language": talk.language,
            "without_owner": "",
            "proposal_duration": "14",
        },
        instance=talk,
    )
    assert not form.is_valid()
    assert set(form.errors) == {"proposal_duration"}

    form = TalkAdminForm(
        data={
            "title": talk.title,
            "description": talk.description,
            "speakers": [speaker.pk],
            "meetup": "",
            "order": talk.order or 1,
            "slides_file": "",
            "slides_url": "",
            "video_url": "",
            "language": talk.language,
            "without_owner": "",
            "proposal_duration": "",
        },
        instance=talk,
    )
    assert form.is_valid()
