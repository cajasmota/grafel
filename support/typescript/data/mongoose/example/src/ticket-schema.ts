import { Schema as S } from "mongoose";

const ObjectId = S.Types.ObjectId;
export const TicketSchema = new S({
  customer: { type: ObjectId, ref: "Customer" },
  tags: [{ type: ObjectId, ref: "Tag" }],
  duplicate: { type: ObjectId, ref: "Duplicate" },
});
