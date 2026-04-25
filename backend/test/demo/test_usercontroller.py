import pytest
import unittest.mock as mock

from src.controllers.usercontroller import UserController


@pytest.fixture
def mocked_dao():
	return mock.MagicMock()


@pytest.fixture
def sut(mocked_dao):
	return UserController(dao=mocked_dao)


@pytest.mark.unit
def test_get_user_by_email_single_match(sut, mocked_dao):
	"""TODO
	Oracle: If exactly one user is found, that user should be returned.
	Arrange: mocked_dao.find should return a list with one user dict.
	Act: call sut.get_user_by_email with a valid email.
	Assert:
	  1) returned value is that user
	  2) mocked_dao.find called exactly once with {'email': email}
	"""
	email = 'jane.doe@example.com'
	expected_user = {'firstName': 'Jane', 'lastName': 'Doe', 'email': email}
	mocked_dao.find.return_value = [expected_user]

	result = sut.get_user_by_email(email=email)
	assert result == expected_user
	mocked_dao.find.assert_called_once_with({'email': email})


@pytest.mark.unit
def test_get_user_by_email_multiple_matches(sut, mocked_dao, capsys):
	"""TODO
	Oracle: If multiple users are found, first one should be returned and warning printed.
	Arrange: mocked_dao.find returns two users with same email.
	Act: call method and collect stdout with capsys.
	Assert:
	  1) first user returned
	  2) warning contains tested email
	  3) DAO called with expected filter
	"""
	email = 'jane.doe@example.com'
	expected_user1 = {'firstName': 'Jane', 'lastName': 'Doe', 'email': email}
	expected_user2 = {'firstName': 'Yaman', 'lastName': 'Alaiash', 'email': email}
	mocked_dao.find.return_value = [expected_user1, expected_user2]

	result = sut.get_user_by_email(email=email)
	captured = capsys.readouterr()

	assert result == expected_user1
	assert f'Error: more than one user found with mail {email}' in captured.out
	mocked_dao.find.assert_called_once_with({'email': email})


@pytest.mark.unit
def test_get_user_by_email_no_match(sut, mocked_dao, capsys):
	"""TODO
	Oracle: If no user matches, method should return None.
	Arrange: mocked_dao.find returns empty list.
	Act + Assert: verify None result and expected stdout behavior.
	"""
	email = 'jane.doe@example.com'
	mocked_dao.find.return_value = []

	result = sut.get_user_by_email(email=email)
	captured = capsys.readouterr()

	assert result == None
	assert captured.out == ''
	mocked_dao.find.assert_called_once_with({'email': email})


@pytest.mark.unit
@pytest.mark.parametrize('email', [
	'jane.doe.example.com',
	'jane.doe@example',
	'jane.doe@',
	'@example.com',
	''
])
def test_get_user_by_email_invalid_email(sut, mocked_dao, email):
	"""TODO
	Oracle: invalid email should raise ValueError before DAO is queried.
	Assert DAO.find is not called.
	"""
	with pytest.raises(ValueError, match='invalid email address'):
		sut.get_user_by_email(email=email)

	mocked_dao.find.assert_not_called()


@pytest.mark.unit
def test_get_user_by_email_db_error_is_propagated(sut, mocked_dao):
	"""TODO
	Oracle: Exceptions from DAO.find should be propagated.
	Arrange: set side_effect on mocked_dao.find.
	Assert: expected exception type/message is raised.
	"""
	email = 'jane.doe@example.com'
	mocked_dao.find.side_effect = RuntimeError('database unavailable')

	with pytest.raises(RuntimeError, match='database unavailable'):
		sut.get_user_by_email(email=email)

	mocked_dao.find.assert_called_once_with({'email': email})
