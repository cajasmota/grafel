import { Component } from "react";
import { OrderList } from "./OrderList";

export class Cart extends Component<{ limit: number }> {
  render() {
    return <OrderList limit={this.props.limit} />;
  }
}
