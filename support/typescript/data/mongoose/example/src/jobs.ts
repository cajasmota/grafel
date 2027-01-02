import mongoose, { Schema } from "mongoose";
import { fakeSchema, jobSchema } from "./job-schema";
import "./virtuals";

mongoose.model("Job", jobSchema);
mongoose.model("Detail", new Schema({}));
mongoose.model("FakeJob", fakeSchema);
mongoose.model("JobGroup", new Schema({ jobs: [jobSchema] }));

const siblings = { left: new Schema({}), right: new Schema({}) };
mongoose.model("LeftJob", siblings.left);
mongoose.model("RightJob", siblings.right);
siblings.left.virtual("customer", { ref: "Customer", localField: "_id", foreignField: "job", justOne: true });

let receiver = siblings.left;
receiver = siblings.right;
receiver.virtual("tag", { ref: "Tag", localField: "_id", foreignField: "job" });

function install() {
  let receiver = siblings.left;
  receiver = siblings.right;
  receiver.virtual("product", { ref: "Product", localField: "_id", foreignField: "job" });
}
install();
