import NextAuth from "next-auth";

const handler = NextAuth({});
export const GET = handler;
export const POST = NextAuth({}) as any;
