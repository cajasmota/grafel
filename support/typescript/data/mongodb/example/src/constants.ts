export const NOTES = 'notes';
export const USERS = 'users';
export const PIPELINE = [{ $lookup: { from: 'archive', as: 'a' } }];
