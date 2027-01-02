import { Schema } from "mongoose";

export const valueSchema = new Schema({
  env: { type: Schema.Types.ObjectId, ref: "Environment" },
}, { _id: false });
valueSchema.methods.label = function () { return "label"; };
valueSchema.statics.kind = function () { return "kind"; };
