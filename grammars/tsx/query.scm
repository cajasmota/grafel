; TypeScript syntax -> facts.
(import_statement) @import
(export_statement) @export
(class_declaration name: (_) @type.name) @type.class
(abstract_class_declaration name: (_) @type.name) @type.class
(interface_declaration name: (_) @type.name) @type.interface
(enum_declaration name: (_) @type.name) @type.enum
(type_alias_declaration name: (_) @type.name value: (_) @alias) @type.alias
(program (lexical_declaration (variable_declarator name: (identifier) @type.name value: (object) @type.object)))
(program (export_statement (lexical_declaration (variable_declarator name: (identifier) @type.name value: (object) @type.object))))
(program (lexical_declaration (variable_declarator name: (identifier) @type.name value: (as_expression (object) @type.object))))
(program (export_statement (lexical_declaration (variable_declarator name: (identifier) @type.name value: (as_expression (object) @type.object)))))
(extends_clause value: (_) @extends)
(extends_type_clause type: (_) @extends)
(implements_clause (_) @implements)
(type_parameters (type_parameter) @typaram)

(function_declaration name: (_) @fn.name) @fn
(generator_function_declaration name: (_) @fn.name) @fn
(function_signature name: (_) @fn.name) @fn
(method_definition name: (_) @fn.name) @fn
(method_signature name: (_) @fn.name) @fn
(abstract_method_signature name: (_) @fn.name) @fn
(variable_declarator name: (identifier) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn
(public_field_definition name: (_) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn
(pair key: (_) @fn.name value: [(arrow_function) (function_expression)] @fn.value) @fn

(public_field_definition name: (_) @var.name) @field
(property_signature name: (_) @var.name) @field
(enum_assignment name: (_) @var.name value: (_) @var.init) @field
(object (pair key: (_) @var.name value: (_) @var.init) @field)
(variable_declarator name: (_) @var.name) @local
(required_parameter pattern: (_) @var.name) @param
(optional_parameter pattern: (_) @var.name) @param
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
