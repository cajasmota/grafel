; Java syntax -> facts. Data only: the engine knows the capture names, not the grammar.
(package_declaration [(identifier) (scoped_identifier)] @package)
(import_declaration) @import

(class_declaration name: (identifier) @type.name) @type.class
(interface_declaration name: (identifier) @type.name) @type.interface
(enum_declaration name: (identifier) @type.name) @type.enum
(record_declaration name: (identifier) @type.name) @type.record
(annotation_type_declaration name: (identifier) @type.name) @type.annotation
(object_creation_expression type: (_) @extends (class_body) @type.anonymous)
(superclass (_) @extends)
(super_interfaces (type_list (_) @implements))
(extends_interfaces (type_list (_) @extends))
(class_declaration type_parameters: (type_parameters (type_parameter) @typaram))
(interface_declaration type_parameters: (type_parameters (type_parameter) @typaram))
(method_declaration type_parameters: (type_parameters (type_parameter) @typaram))

(method_declaration type: (_) @returns name: (identifier) @method.name parameters: (formal_parameters) @params) @method
(constructor_declaration name: (identifier) @method.name parameters: (formal_parameters) @params) @constructor

(field_declaration type: (_) @var.type declarator: (variable_declarator name: (identifier) @var.name value: (_)? @var.init)) @field
(constant_declaration type: (_) @var.type declarator: (variable_declarator name: (identifier) @var.name value: (_)? @var.init)) @field
(enum_constant name: (identifier) @var.name) @field.enum
(record_declaration parameters: (formal_parameters (formal_parameter type: (_) @var.type name: (identifier) @var.name) @field))

(local_variable_declaration type: (_) @var.type declarator: (variable_declarator name: (identifier) @var.name value: (_)? @var.init)) @local
(formal_parameter type: (_) @var.type name: (identifier) @var.name) @local
(spread_parameter (_) @var.type (variable_declarator name: (identifier) @var.name)) @local.array
(enhanced_for_statement type: (_) @var.type name: (identifier) @var.name value: (_) @var.each) @local
(catch_formal_parameter (catch_type . (_) @var.type) name: (identifier) @var.name) @local
(resource type: (_) @var.type name: (identifier) @var.name value: (_) @var.init) @local
(instanceof_expression right: (_) @var.type name: (identifier) @var.name) @local
(type_pattern (_) @var.type (identifier) @var.name) @local
(lambda_expression parameters: (identifier) @lambda.param) @lambda
(lambda_expression parameters: (inferred_parameters (identifier) @lambda.param)) @lambda

(method_invocation name: (identifier) @call.name) @call
(method_reference) @ref
(object_creation_expression type: (_) @new.type) @new
(marker_annotation name: (_) @annotation.name) @annotation
(annotation name: (_) @annotation.name) @annotation
