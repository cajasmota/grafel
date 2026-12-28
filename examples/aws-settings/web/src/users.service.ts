import { AdminGetUserCommand, CognitoIdentityProviderClient, InitiateAuthCommand } from '@aws-sdk/client-cognito-identity-provider';

export class UsersService {
  private readonly client = new CognitoIdentityProviderClient({});
  private readonly userPoolId = process.env.COGNITO_USER_POOL;

  find(username: string) {
    return this.client.send(new AdminGetUserCommand({ UserPoolId: this.userPoolId, Username: username }));
  }

  login(clientId: string, username: string) {
    return this.client.send(new InitiateAuthCommand({ ClientId: clientId, AuthFlow: 'USER_PASSWORD_AUTH', AuthParameters: { USERNAME: username } }));
  }
}
