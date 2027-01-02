const { Schema } = require("mongoose");
const gallery = { virtual(name, options) {} };
gallery.virtual("photos", { ref: "Product" });
