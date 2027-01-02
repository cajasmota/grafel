import mongoose from "mongoose";
import { TicketSchema } from "./ticket-schema";

export const Ticket = mongoose.model("Ticket", TicketSchema);

const fake = { model(name: string, schema: unknown) {} };
fake.model("Customer", TicketSchema);

const ObjectId = mongoose.Schema.Types.ObjectId;
const postSchema = mongoose.Schema({
  meta: { editor: { type: ObjectId, ref: "Customer" }, tags: [{ type: ObjectId, ref: "Tag" }] },
  order: { type: { lines: [{ product: { type: ObjectId, ref: "Product" }, count: Number }] } },
  dynamic: { type: ObjectId, ref: () => Ticket },
  variable: { type: ObjectId, refPath: "kind", ref: "Ticket" },
});
export const Post = mongoose.models.Post || mongoose.model<IPost>("Post", postSchema);
const plain = { ref: "main" };
const reactProps = { ref: "Ticket" };
