"""Resolve constant declarations and evaluate the parsed configuration."""

from .parser import ConfigError, parse


def fail(message, node):
    """Raise a semantic error annotated with the relevant source position."""
    raise ConfigError(f"{message} at line {node.meta.line}, "
                      f"column {node.meta.column}")


def evaluate_dictionary(node, constants):
    """Evaluate dictionary entries, rejecting repeated keys."""
    result = {}
    for pair in node.children:
        name, value = pair.children
        key = str(name)
        if key in result:
            fail(f"Duplicate dictionary key {key}", pair)
        result[key] = evaluate_value(value, constants)
    return result


def evaluate_value(node, constants):
    """Convert a number, dictionary or constant reference to its value."""
    if node.data == "number":
        return int(str(node.children[0]), 16)
    if node.data == "dictionary":
        return evaluate_dictionary(node, constants)
    name = str(node.children[0])
    if name not in constants:
        fail(f"Undefined constant {name}", node)
    return constants[name]


def evaluate(source):
    """Evaluate declarations in order and return the final root value."""
    tree = parse(source)
    constants = {}
    for declaration in tree.children[:-1]:
        name, value = declaration.children
        key = str(name)
        if key in constants:
            fail(f"Duplicate constant {key}", declaration)
        constants[key] = evaluate_value(value, constants)
    return evaluate_value(tree.children[-1], constants)
