import mongoose from "mongoose";
import { Prop, Schema } from "other";
import { Schema as NestSchema } from "@nestjs/mongoose";

mongoose.model("Other", Schema({ tag: { ref: "Tag" } }));

function local() {
  const Schema = (fields: object) => fields;
  mongoose.model("Local", Schema({ tag: { ref: "Tag" } }));
}

@NestSchema()
export class ForeignProp {
  @Prop({ type: [{ type: mongoose.Schema.Types.ObjectId, ref: 'Label' }] }) labels: unknown;
}
