import React from "react";
import { Frame } from "./Frame";

export class ClassComponent extends React.Component {
  render() {
    return <div />;
  }
}

export class PlainClass {
  render() {
    return <div />;
  }
}

export function ClassHost() {
  return <Frame a={ClassComponent} b={PlainClass} />;
}
