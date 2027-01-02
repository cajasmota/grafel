import { Schema } from "mongoose";
import { fakeSchema, jobSchema } from "./job-schema";

jobSchema.virtual("details", { ref: "Detail", localField: "_id", foreignField: "_jobId" });
const alias = jobSchema;
alias.virtual("customer", { ref: "Customer", localField: "_id", foreignField: "_jobId", justOne: true });
jobSchema.virtual("full").get(() => "full");
jobSchema.virtual("dynamic", { ref: () => pick(), localField: "_id", foreignField: "_jobId" });
fakeSchema.virtual("fake", { ref: "Detail", localField: "_id", foreignField: "_jobId" });
jobSchema.options.virtual("notASchema", { ref: "Tag", localField: "_id", foreignField: "_jobId" });
const unusedSchema = new Schema({});
unusedSchema.virtual("unused", { ref: "Tag", localField: "_id", foreignField: "_jobId" });
jobSchema.virtual("otherCustomer", { ref: "Customer", localField: "_id", foreignField: "_jobId" });
jobSchema.virtual("spread", { ref: "Tag", ...{ ref: "Product" } });
jobSchema.virtual("unknownSpread", { ref: "Tag", ...moreOptions });
