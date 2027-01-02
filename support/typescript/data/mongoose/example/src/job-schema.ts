import { Schema } from "mongoose";

export const jobSchema = new Schema({});
export const fakeSchema = { virtual(name: string, options: unknown) {} };
