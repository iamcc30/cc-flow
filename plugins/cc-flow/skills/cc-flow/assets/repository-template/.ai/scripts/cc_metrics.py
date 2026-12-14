"""Source metrics used by the CC Flow review scanner. No project code is executed."""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import re

from tree_sitter_language_pack import get_parser


# Inclusive upper bounds of the normal and attention bands.
LIMITS = {
    "file_lines": (300, 500),
    "function_lines": (50, 80),
    "nesting": (3, 4),
    "parameters": (5, 7),
    "complexity": (10, 15),
}
LANGUAGES = {
    "c": "c h", "cpp": "cc cpp cxx hpp hh hxx", "objc": "m",
    "go": "go", "swift": "swift", "java": "java", "kotlin": "kt kts",
    "python": "py pyw", "javascript": "js jsx cjs mjs", "typescript": "ts mts cts uts",
    "tsx": "tsx", "vue": "vue uvue", "rust": "rs", "csharp": "cs",
}
EXTENSIONS = {"." + ext: lang for lang, names in LANGUAGES.items() for ext in names.split()}
FUNCTIONS = set("""
    function_declaration method_declaration function_definition method_definition
    arrow_function function_expression generator_function generator_function_declaration
    function_item func_literal lambda_expression lambda_literal closure_expression
    anonymous_function local_function_statement constructor_declaration
    init_declaration deinit_declaration computed_property
""".split())
SCOPES = set("class_definition class_declaration struct_specifier class_specifier impl_item object_declaration".split())
BRANCHES = set("""
    if_statement if_expression elif_clause guard_statement for_statement for_in_statement
    for_range_loop enhanced_for_statement foreach_statement while_statement do_statement
    do_while_statement repeat_while_statement while_expression for_expression loop_expression
    conditional_expression ternary_expression catch_clause catch_block except_clause
""".split())
SWITCHES = set("""
    switch_statement switch_expression expression_switch_statement type_switch_statement
    select_statement match_expression match_statement when_expression try_statement try_expression
""".split())
CASES = set("""
    case_statement switch_case expression_case type_case communication_case switch_label
    switch_entry when_entry match_arm case_clause switch_expression_arm
""".split())
LOGICAL = {"binary_expression", "boolean_operator", "conjunction_expression", "disjunction_expression"}
parser = lru_cache(maxsize=None)(get_parser)

# Linkage braces inside separate preprocessor branches confuse the C grammar.
# Mask only paired, brace-only C++ guards in the in-memory parser input.
LINKAGE = re.compile(
    rb'(?m)^[ \t]*#[ \t]*(?:ifdef|if)[ \t]+(?:defined[ \t]*\(?[ \t]*)?__cplusplus\)?[ \t]*\r?\n'
    rb'(?P<link>[ \t]*(?:extern[ \t]+"C"[ \t]*)?(?P<brace>[{}])[ \t]*)\r?\n'
    rb'[ \t]*#[ \t]*endif\b')


def mask_linkage(data):
    matches = list(LINKAGE.finditer(data))
    if [m["brace"] for m in matches] != [b"{", b"}"]:
        return data
    source = bytearray(data)
    for match in matches:
        start, end = match.span("link")
        source[start:end] = b" " * (end - start)
    return bytes(source)


@dataclass
class Function:
    name: str
    line: int
    function_lines: int
    parameters: int
    nesting: int = 0
    complexity: int = 1


def child(node, *types):
    return next((c for c in node.named_children if c.type in types), None)


def identifier(node):
    return node.text.decode("utf-8", errors="replace").strip()[:120] if node else ""


def declaration(node, lang):
    if lang == "objc" and node.type == "method_definition":
        return child(node, "identifier"), None
    if lang == "kotlin":
        return child(node, "simple_identifier"), child(node, "function_value_parameters", "lambda_parameters")
    name = node.child_by_field_name("name")
    args = node.child_by_field_name("parameters")
    if lang in ("c", "cpp", "objc"):
        part = node.child_by_field_name("declarator")
        while part:
            args = args or part.child_by_field_name("parameters")
            name = part if part.type != "lambda_declarator" else None
            part = part.child_by_field_name("declarator")
    return name, args


def function_name(node, name, lang):
    if node.type in ("init_declaration", "deinit_declaration"):
        return node.type.split("_")[0]
    parent = node.parent
    binding = {"variable_declarator": "name", "property_declaration": "name",
               "assignment": "left", "pair": "key", "init_declarator": "declarator"}
    if not name and parent.type in binding:
        name = parent.child_by_field_name(binding[parent.type])
    label = identifier(name) or "<" + node.type + ">"
    if lang == "go" and node.type == "method_declaration":
        receiver = node.child_by_field_name("receiver")
        if receiver and receiver.named_children:
            label = identifier(receiver.named_children[0].child_by_field_name("type")) + "." + label
    return label


def swift_parameters(node):
    signature = node.child_by_field_name("type")
    if signature and signature.type == "lambda_function_type":
        args = child(signature, "lambda_function_type_parameters")
        if args:
            return sum(c.type == "lambda_parameter" for c in args.named_children)
    return sum(c.type == "parameter" for c in node.named_children)


def parameter_count(node, args, lang):
    if lang == "swift":
        return swift_parameters(node)
    if lang == "objc" and node.type == "method_definition":
        return sum(c.type == "method_parameter" for c in node.named_children)
    if args is None:
        return int(node.child_by_field_name("parameter") is not None)
    if args.type == "identifier":
        return 1
    params = [c for c in args.named_children if c.type not in
              ("keyword_separator", "positional_separator", "comment", "line_comment", "block_comment")]
    if lang == "go":
        return sum(max(1, len(c.children_by_field_name("name"))) for c in params)
    if lang == "kotlin":
        return sum(c.type in ("parameter", "variable_declaration", "multi_variable_declaration") for c in params)
    if lang in ("c", "cpp", "objc") and args.text.strip() == b"(void)":
        return 0
    return len(params)


def is_else_if(node):
    if node.type not in ("if_expression", "if_statement"):
        return False
    parent = node.parent
    if parent.type == "else_clause":
        return True
    if parent.type == "control_structure_body":
        node, parent = parent, parent.parent
    return parent.child_by_field_name("alternative") == node or (
        node.prev_sibling is not None and node.prev_sibling.type in ("else", "elif"))


def measure_branch(node, fn, depth):
    kind = node.type
    if kind in BRANCHES or kind in SWITCHES:
        fn.complexity += kind in BRANCHES
        if kind != "elif_clause" and not is_else_if(node):
            depth += 1
        fn.nesting = max(fn.nesting, depth)
    elif kind in CASES:
        if not node.text.lstrip().startswith((b"default", b"else", b"case _:", b"_ =>")):
            fn.complexity += 1
    elif kind in LOGICAL:
        fn.complexity += sum(c.type in ("&&", "||", "and", "or") for c in node.children)
    return depth


def functions(root, lang, offset):
    # An inner function has its own decisions, not its parent's control depth.
    stack = [(root, "", None, 0)]
    while stack:
        node, scope, fn, depth = stack.pop()
        kind = node.type
        if kind in SCOPES:
            name = node.child_by_field_name("name") or child(node, "type_identifier")
            if name:
                scope += identifier(name) + "."
        elif kind in FUNCTIONS:
            if kind in ("method_declaration", "function_declaration") and not (
                    node.child_by_field_name("body") or child(node, "function_body")):
                continue
            name, args = declaration(node, lang)
            label = function_name(node, name, lang)
            count = parameter_count(node, args, lang)
            line = node.start_point.row + 1
            end = node.end_point.row + int(node.end_point.column > 0)
            fn = Function(scope + label, line + offset, end - line + 1, count)
            yield fn
            depth = 0
            scope = fn.name + "."
        elif fn is not None:
            depth = measure_branch(node, fn, depth)
        stack.extend((c, scope, fn, depth) for c in reversed(node.named_children))


def script_blocks(data, lang):
    if lang != "vue":
        source = mask_linkage(data) if lang in ("c", "cpp") and b"__cplusplus" in data else data
        yield lang, source, 0
        return
    document = parser("vue").parse(data).root_node
    if document.has_error:
        yield None, b"", 0
    for element in document.named_children:
        if element.type != "script_element":
            continue
        raw = child(element, "raw_text")
        if raw:
            tag = element.children[0].text
            grammar = "tsx" if re.search(rb"lang\s*=\s*['\"]?[jt]sx\b", tag, re.I) else "typescript"
            yield grammar, raw.text, raw.start_point.row


def analyze(data, lang):
    groups = defaultdict(list)
    errors = False
    for syntax, source, offset in script_blocks(data, lang):
        if syntax is None:
            errors = True
            continue
        tree = parser(syntax).parse(source)
        errors |= tree.root_node.has_error
        for fn in functions(tree.root_node, syntax, offset):
            groups[fn.name].append(fn)
    return groups, errors


def compare(before, after, language, old_language=None):
    """Report new or increased over-limit values. Unchanged debt stays in inventory."""
    old, old_error = analyze(before, old_language or language)
    new, new_error = analyze(after, language)
    findings = []

    def report(name, line, metric, previous, value):
        normal, attention = LIMITS[metric]
        if value > normal and value > previous:
            findings.append(dict(name=name, line=line, metric=metric, before=previous, value=value,
                                 level="priority" if value > attention else "attention"))

    report(None, 1, "file_lines", len(before.splitlines()), len(after.splitlines()))
    for name, items in new.items():
        # Match unchanged overloads/closures first, even after a reorder.
        candidates = list(old.get(name, []))
        unmatched = []
        for fn in items:
            match = next((f for f in candidates if same_metrics(f, fn)), None)
            if match:
                candidates.remove(match)
            else:
                unmatched.append(fn)
        for fn in unmatched:
            prior = min(candidates, key=lambda f: abs(f.line - fn.line), default=None)
            if prior:
                candidates.remove(prior)
            for metric in ("function_lines", "nesting", "parameters", "complexity"):
                report(name, fn.line, metric, getattr(prior, metric, 0), getattr(fn, metric))
    return findings, old_error or new_error


def same_metrics(a, b):
    return (a.function_lines, a.nesting, a.parameters, a.complexity) == (
        b.function_lines, b.nesting, b.parameters, b.complexity)
