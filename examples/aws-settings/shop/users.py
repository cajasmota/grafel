import os
import boto3


class Repo:
    def admin_create_user(self, UserPoolId, Username):
        return {"pool": UserPoolId, "user": Username}


class Users:
    def __init__(self):
        self.client = boto3.client("cognito-idp")
        self.pool = os.getenv("COGNITO_USER_POOL")

    def find(self, name):
        return self.client.admin_get_user(UserPoolId=self.pool, Username=name)

    def add(self, name):
        return self.client.admin_create_user(UserPoolId=self.pool, Username=name)

    def login(self, client_id, name):
        return self.client.initiate_auth(ClientId=client_id, AuthFlow="USER_PASSWORD_AUTH", AuthParameters={"USERNAME": name})

    def sign_up(self, client_id, name):
        return self.client.sign_up(ClientId=client_id, Username=name, Password="x")

    def local(self, name):
        return Repo().admin_create_user(UserPoolId=self.pool, Username=name)
