// One file per grammar version. It pulls in the generated sources untouched, from their own folder.
// The program looks for tree_sitter_<name of the folder>.
#define tree_sitter_c_sharp tree_sitter_csharp
#include "../../vendor/csharp/src/parser.c"
