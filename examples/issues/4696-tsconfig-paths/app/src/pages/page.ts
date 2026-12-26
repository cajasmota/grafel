import { Tool } from 'providers/tool'; export class Page { constructor(private tool: Tool) {} open() { this.tool.go(); } }
