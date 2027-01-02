import mongoose, { Schema } from "mongoose";
import { valueSchema } from "./value-schema";

mongoose.model("Environment", new Schema({}));

const variableSchema = new Schema({ values: [valueSchema] });
mongoose.model("Variable", variableSchema);
mongoose.model("SharedVariable", variableSchema);
mongoose.model("TypedList", new Schema({ values: { type: [valueSchema] } }));
mongoose.model("TypedValue", new Schema({ value: { type: valueSchema } }));
mongoose.model("InlineValue", new Schema({
  value: new Schema({ env: { type: Schema.Types.ObjectId, ref: "Environment" } }),
}));

const first = new Schema({ self: [first], second, value: valueSchema });
const second = new Schema({
  first,
  env: { type: Schema.Types.ObjectId, ref: "Environment" },
  product: { type: Schema.Types.ObjectId, ref: "Product" },
});
mongoose.model("CyclicValue", first);
mongoose.model("MixedValue", new Schema({ single: valueSchema, list: [valueSchema] }));
