const mongoose = require("mongoose");
const { Schema } = mongoose;
const { Schema: S } = require("mongoose");

mongoose.model("Customer", new Schema({}));
mongoose.model("Tag", S({ parent: { type: S.Types.ObjectId, ref: "Tag" } }));
mongoose.model("Product", mongoose.Schema({}));
mongoose.model("Duplicate", new Schema({}));
mongoose.model("Duplicate", new Schema({ customer: { type: Schema.Types.ObjectId, ref: "Customer" } }));
