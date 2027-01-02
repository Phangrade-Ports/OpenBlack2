"""Name the symbols library objects define and use, in a module's symbols.txt.

A library object links by name: what it references has to carry the library's own spelling in the
split of whichever unit holds it, and every other unit has to call the object's functions by the
names it defines. Statics stay private to the object, so they are left alone.
"""

from collections import defaultdict
import re

from symbols_txt import Symbol, canonicalize, format_fields, parse, split_attrs

PLACEHOLDER = re.compile(r"(?:fn|lbl|data|gap|jpt)_(?:0x)?[0-9A-Fa-f]+$")


class Table:
    def __init__(self, text):
        self.symbols = [[s.name, s.section, s.addr, split_attrs(s.attrs)] for s in parse(text)]
        self.at = defaultdict(list)
        self.named = defaultdict(list)
        for symbol in self.symbols:
            self.at[symbol[2]].append(symbol)
            self.named[symbol[0]].append(symbol)

    def rename(self, symbol, name):
        self.named[symbol[0]].remove(symbol)
        symbol[0] = name
        self.named[name].append(symbol)

    def add(self, name, section, address, fields):
        symbol = [name, section, address, fields]
        self.symbols.append(symbol)
        self.at[address].append(symbol)
        self.named[name].append(symbol)
        return symbol

    def cut(self, address):
        """End the symbols that reach past an address there, and label the rest."""
        rest, section = 0, None
        for symbol in self.symbols:
            end = symbol[2] + int(symbol[3].get("size", "0"), 16)
            if symbol[2] < address < end:
                symbol[3]["size"] = f"0x{address - symbol[2]:X}"
                rest, section = max(rest, end - address), symbol[1]
        if rest and not self.at[address]:
            self.add(f"lbl_{address:08X}", section, address,
                     {"type": "object", "size": f"0x{rest:X}"})

    def set_name(self, name, address, section, function):
        for other in list(self.named[name]):
            if other[2] != address and other[3].get("scope") != "local":
                prefix = "fn" if other[3].get("type") == "function" else "lbl"
                self.rename(other, f"{prefix}_{other[2]:08X}")
        self.cut(address)
        here = self.at[address]
        found = next((s for s in here if s[0] == name), None)
        if found is None and here:
            found = next((s for s in here if PLACEHOLDER.match(s[0])), here[0])
            self.rename(found, name)
        if found is None:
            found = self.add(name, section, address, {})
        found[3]["type"] = "function" if function else "object"
        found[3]["scope"] = "global"

    def set_static(self, name, address, section):
        """A static is only a function start to the other units: name it where nothing else has the name."""
        self.cut(address)
        if not self.at[address]:
            self.add(f"fn_{address:08X}", section, address, {"type": "function", "scope": "local"})
        symbol = self.at[address][0]
        if PLACEHOLDER.match(symbol[0]) and not self.named[name] and "$$$" not in name:
            self.rename(symbol, name)
            symbol[3]["scope"] = "local"

    def own_data(self, placement, section):
        """Size the member's external data up to its next symbol, and drop generated labels inside.

        Other units can only refer to the object's data through its external names, plus an offset.
        """
        if section.name == ".text":
            return
        base = placement.sections[section.index]
        starts = sorted({base + s.value for s in placement.member.definitions.values() if s.section == section.index})
        external = {a for a in placement.names.values() if base <= a < base + section.size}
        for start, end in zip(starts, [*starts[1:], base + section.size]):
            if start not in external:
                continue
            for symbol in [s for s in self.symbols if start < s[2] < end and PLACEHOLDER.match(s[0])]:
                self.symbols.remove(symbol)
                self.at[symbol[2]].remove(symbol)
                self.named[symbol[0]].remove(symbol)
            for symbol in self.at[start]:
                symbol[3]["size"] = f"0x{end - start:X}"

    def render(self):
        lines = [format_fields(Symbol("", name, section, address, None), {**fields, "@name": name})
                 for name, section, address, fields in self.symbols]
        return canonicalize("\n".join(lines) + "\n")


def apply_symbols(path, selected, section_at):
    """Write the names of the selected (placement, sections, ranges) members into symbols.txt."""
    table = Table(path.read_text(encoding="utf-8"))
    functions = set()
    for placement, _, _ in selected:
        functions |= placement.called
    for placement, _, spans in selected:
        for name, address in placement.names.items():
            table.set_name(name, address, section_at(address), address in functions)
        for name, address in placement.statics.items():
            table.set_static(name, address, section_at(address))
        for start, end in spans.values():
            table.cut(start)
            table.cut(end)
            if section_at(start) == ".text" and not table.at[start]:
                # exsup3.obj starts with data. dtk would count it to the function before, as a jump table.
                table.set_static(f"fn_{start:08X}", start, ".text")
    for placement, sections, _ in selected:
        for section in sections:
            table.own_data(placement, section)
    path.write_text(table.render(), encoding="utf-8", newline="\n")
