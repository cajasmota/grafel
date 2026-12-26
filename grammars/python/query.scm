; Python syntax -> facts.
(import_statement) @import
(import_from_statement) @import.from
(class_definition name: (_) @type.name) @type.class
(class_definition superclasses: (argument_list [(identifier) (attribute) (subscript)] @extends))
(function_definition name: (_) @fn.name) @fn
(assignment left: (_) @var.name) @assign
(named_expression name: (_) @var.name) @walrus
(parameters (_) @param)
(lambda_parameters (_) @param)
(for_statement left: (_) @var.name right: (_) @each) @loop
(for_in_clause left: (_) @var.name right: (_) @each) @loop.comp
(as_pattern (_) @value alias: (as_pattern_target (_) @var.name)) @as
(return_statement (_) @value) @return
(call function: [(identifier) (attribute)] @callee) @call
(decorator) @annotation
