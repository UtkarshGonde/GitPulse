from database.connection import test_connection


if test_connection():

    print("\nGitPulse database configuration successful.")

else:

    print("\nPlease check your database configuration.")