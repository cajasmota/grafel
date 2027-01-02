import mongoose from "mongoose";
import { Schema } from "other";

mongoose.model("Other", Schema({ tag: { ref: "Tag" } }));

function local() {
  const Schema = (fields: object) => fields;
  mongoose.model("Local", Schema({ tag: { ref: "Tag" } }));
}
