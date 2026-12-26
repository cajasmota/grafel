; JavaScript syntax -> facts. The same capture names as grammars/typescript/query.scm. Only what
; JavaScript has: no types, interfaces, enums or aliases, and parameters are bare identifiers (formal_parameters),
; so a parameter is an identifier there, or an assignment pattern with an identifier on its left.
(import_statement) @import
(export_statement) @export
(class_declaration name: (_) @type.name) @type.class
(program (lexical_declaration (variable_declarator name: (identifier) @type.name value: (object) @type.object)))
(program (export_statement (lexical_declaration (variable_declarator name: (identifier) @type.name value: (object) @type.object))))
(class_heritage (_) @extends)

(function_declaration name: (_) @fn.name) @fn
(generator_function_declaration name: (_) @fn.name) @fn
(method_definition name: (_) @fn.name) @fn
(variable_declarator name: (identifier) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn
(field_definition property: (_) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn
(pair key: (_) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn

(field_definition property: (_) @var.name) @field
(object (pair key: (_) @var.name value: (_) @var.init) @field)
(variable_declarator name: (_) @var.name) @local
(formal_parameters (identifier) @var.name @param)
(formal_parameters (assignment_pattern left: (identifier) @var.name) @param)
(arrow_function parameter: (identifier) @var.name) @param.bare
(for_in_statement left: (_) @var.name right: (_) @each) @loop
(catch_clause parameter: (identifier) @var.name) @catch
(return_statement (_) @value) @return

(call_expression function: [(identifier) (member_expression)] @callee) @call
(call_expression function: (await_expression [(identifier) (member_expression)] @callee)) @call
(new_expression constructor: (identifier) @new.type) @new
(decorator) @annotation

; JSX: an element is a use of its component (a call of it). Lower-case names are HTML: the extractor leaves them out.
(jsx_self_closing_element name: [(identifier) (member_expression)] @callee) @call
(jsx_opening_element name: [(identifier) (member_expression)] @callee) @call

; CommonJS: `const x = require("m")` (a declaration with a call as its value), and any assignment, which is read as
; `module.exports = ...` or `exports.name = ...` by the extractor.
(variable_declarator value: (call_expression)) @cjs.decl
(assignment_expression) @cjs.assign
; A call through a computed callee (`handlers[key]()`): its target cannot be known; the extractor keeps it open, as an unresolved link.
(call_expression function: (subscript_expression) @open.callee) @open
