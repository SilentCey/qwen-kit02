"""ex10 — voir SPEC.md."""


class CSVError(ValueError):
    def __init__(self, message, line):
        super().__init__(message)
        self.line = line


def _check_delimiter(delimiter):
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in ('"', "\r", "\n"):
        raise ValueError(f"délimiteur invalide : {delimiter!r}")


def _is_eol(text, i):
    """Vrai si text[i:] commence par une fin de ligne ; renvoie 2 pour \r\n, 1 pour \n."""
    if i < len(text) and text[i] == "\n":
        return 1
    if i + 1 < len(text) and text[i] == "\r" and text[i + 1] == "\n":
        return 2
    return 0


def parse_csv(text, delimiter=","):
    _check_delimiter(delimiter)
    n = len(text)
    i = 0
    line = 1
    rows = []
    while i < n:
        row = []
        rows.append(row)
        while True:
            if i < n and text[i] == '"':
                # champ entre guillemets
                start_line = line
                i += 1
                buf = []
                closed = False
                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    elif ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                        buf.append("\r\n")
                        i += 2
                        line += 1
                    elif ch == "\n":
                        buf.append("\n")
                        i += 1
                        line += 1
                    else:
                        buf.append(ch)
                        i += 1
                if not closed:
                    raise CSVError("guillemet jamais fermé", start_line)
                # après le guillemet fermant : délimiteur, fin de ligne ou fin de texte
                eol = _is_eol(text, i)
                if i < n and text[i] != delimiter and not eol:
                    raise CSVError("caractère inattendu après guillemet fermant", line)
                row.append("".join(buf))
                if i >= n:
                    break
                if text[i] == delimiter:
                    i += 1
                    continue
                i += eol
                line += 1
                break
            # champ non guillemeté
            buf = []
            saw_delim = False
            ended = False
            while i < n:
                ch = text[i]
                if ch == delimiter:
                    i += 1
                    saw_delim = True
                    break
                if ch == '"':
                    raise CSVError("guillemet dans un champ non guillemeté", line)
                eol = _is_eol(text, i)
                if eol:
                    i += eol
                    line += 1
                    ended = True
                    break
                buf.append(ch)
                i += 1
            row.append("".join(buf))
            if ended:
                break
            if not saw_delim:
                break  # EOF en plein champ
            continue  # délimiteur consommé : champ suivant (éventuellement vide en fin de texte)
    return rows


def write_csv(rows, delimiter=","):
    _check_delimiter(delimiter)
    out = []
    for row in rows:
        if not row:
            raise ValueError("ligne sans aucun champ")
        fields = []
        for f in row:
            if not isinstance(f, str):
                raise ValueError(f"champ non str : {f!r}")
            if delimiter in f or '"' in f or "\n" in f or "\r" in f:
                fields.append('"' + f.replace('"', '""') + '"')
            else:
                fields.append(f)
        out.append(delimiter.join(fields) + "\n")
    return "".join(out)
