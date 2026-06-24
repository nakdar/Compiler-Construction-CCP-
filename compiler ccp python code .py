import re
# ==============================================================================
# 1. LEXER / TOKENIZER (With 52 Keywords + Their Sign Language Emojis Linked)
# ==============================================================================
# Dictionary mapping standard keywords to their custom sign language emojis
SIGN_KEYWORDS_MAP = {
    # Core Structure & Commands
    'CREATE': '🏗️', 'TABLE': '📊', 'VIEW': '👀', 'AS': '🔄', 'SELECT': '📑', 
    'FROM': '👈', 'WHERE': '🔍', 'ORDER': '🔢', 'BY': '🎯', 'INSERT': '📥', 
    'INTO': '➡️', 'VALUES': '📝', 'UPDATE': '⚙️', 'SET': '📌', 'DELETE': '🗑️',
  # Logical Operators & Conditions
    'AND': '➕', 'OR': '⚖️', 'NOT': '🚫', 'IN': '📦', 'LIKE': '👥', 
    'BETWEEN': '↔️', 'IS': '✔️', 'NULL': '🕳️', 'CHECK': '✅', 'UNIQUE': '💎',
    
    # Joins, Constraints & Alteration
    'JOIN': '🤝', 'LEFT': '⬅️', 'RIGHT': '➡️', 'INNER': '🔲', 'ALTER': '🛠️', 
    'DROP': '❌', 'ADD': '➕', 'COLUMN': '💈', 'CONSTRAINT': '🔒', 'PRIMARY': '🥇', 
    'FOREIGN': '🌐',
    
    # Admin, Database Control & Advanced
    'REFERENCES': '🔗', 'INDEX': '📖', 'DEFAULT': '⚙️', 'COMMIT': '💾', 
    'ROLLBACK': '↩️', 'TRIGGER': '⚡', 'PROCEDURE': '🛠️', 'FUNCTION': '🧱',
    
    # Database Datatypes
    'INT': '🔢', 'INTEGER': '🔟', 'VARCHAR': '🔤', 'TEXT': '📄', 
    'CHAR': '🔠', 'NUMBER': '🪙', 'DATE': '📅', 'TIMESTAMP': '⏰'
}

# Regex generate karne ke liye saare English words aur unke Signs ko nikalna
all_words = list(SIGN_KEYWORDS_MAP.keys())
all_signs = [v for v in SIGN_KEYWORDS_MAP.values() if v.strip()]

KEYWORDS_REGEX = r'\b(' + '|'.join(all_words) + r')\b'
# Signs ko regex pattern mein match karne ke liye join karna
SIGNS_REGEX = '|'.join(re.escape(s) for s in set(all_signs))

TOKEN_RULES = [
    ('PROG_START',     r'👐'),
    ('PROG_END',       r'🔄'),
    ('LIST_START',     r'👉'),
    ('LIST_END',       r'🔁'),
    ('OPEN_PAREN',     r'\('),
    ('CLOSE_PAREN',    r'\)'),
    ('COMMA',          r','),
    ('EQUALS',         r'='),
    ('SIGN_KEYWORD',   SIGNS_REGEX),      # Emojis ko pehchanne ke liye rule
    ('KEYWORD',        KEYWORDS_REGEX),   # English words ko pehchanne ke liye rule
    ('STRING',         r'"[^"]*"|\'[^\']*\''),
    ('NUMBER',         r'\b\d+\b'),
    ('IDENT',          r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'),
    ('SKIP',           r'[ \t\n\r]+'),  
    ('MISMATCH',       r'.'),           
]

def tokenize(source_code):
    regex_pattern = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_RULES)
    tokens = []
    for match in re.finditer(regex_pattern, source_code):
        kind = match.lastgroup
        value = match.group(kind)
        if kind == 'SKIP': 
            continue
        elif kind == 'MISMATCH': 
            return None, f"Lexical Error: Unexpected symbol '{value}'"
        
        # Agar koi Sign Language Emoji milti hai, toh usko standard English keyword mein badalna
        elif kind == 'SIGN_KEYWORD':
            # Reverse lookup maps se pata lagane ke liye ke kis keyword ka emoji hai
            english_word = [k for k, v in SIGN_KEYWORDS_MAP.items() if v == value][0]
            tokens.append({'type': 'KEYWORD', 'value': english_word})
        else: 
            tokens.append({'type': kind, 'value': value})
    return tokens, None

def display_token_table(tokens):
    print("\n" + "="*45)
    print(f"{'TOKEN TYPE':<22} | {'VALUE / MAPPED WORD':<15}")
    print("="*45)
    for tok in tokens:
        print(f"{tok['type']:<22} | {tok['value']:<15}")
    print("="*45 + "\n")
# ==============================================================================
# 2. PARSER (Grammar Validation)
# ==============================================================================
class SignGrammarParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.cursor = 0

    def current_token(self):
        if self.cursor < len(self.tokens): return self.tokens[self.cursor]
        return None

    def match_token(self, token_type, value=None):
        tok = self.current_token()
        if tok and tok['type'] == token_type:
            if value and tok['value'] != value: return False
            self.cursor += 1
            return True
        return False

    def validate(self):
        if not self.match_token('PROG_START'): return False, "Error: Program must start with '👐'"
        if not self.parse_stmt_list(): return False, f"Syntax Error: Invalid sequence near '{self.current_token()}'"
        if not self.match_token('PROG_END'): return False, "Error: Program must end with '🔄'"
        if self.cursor < len(self.tokens): return False, "Error: Extra symbols found after program closure"
        return True, "Success"

    def parse_stmt_list(self):
        if not self.match_token('LIST_START'): return False
        if not self.parse_stmt(): return False
        while self.current_token() and self.current_token()['type'] == 'LIST_START':
            if not self.parse_stmt_list(): return False
        if not self.match_token('LIST_END'): return False
        return True

    def parse_stmt(self):
        tok = self.current_token()
        if not tok: return False
        if tok['value'] == 'CREATE':
            next_tok = self.tokens[self.cursor + 1] if self.cursor + 1 < len(self.tokens) else None
            if next_tok and next_tok['value'] == 'VIEW': return self.parse_create_view()
            return self.parse_create_table()
        elif tok['value'] == 'SELECT': return self.parse_select_stmt()
        return False
  def parse_create_table(self):
        self.match_token('KEYWORD', 'CREATE')
        if not self.match_token('KEYWORD', 'TABLE'): return False
        if not self.match_token('IDENT'): return False
        if not self.match_token('OPEN_PAREN'): return False
        if not self.parse_col_def_list(): return False
        if not self.match_token('CLOSE_PAREN'): return False
        return True

    def parse_col_def_list(self):
        if not self.parse_col_def(): return False
        if self.match_token('COMMA'): return self.parse_col_def_list()
        return True

    def parse_col_def(self):
        if not self.match_token('IDENT'): return False
        if not self.match_token('KEYWORD'): return False  # Datatype keyword validation
        return True

    def parse_create_view(self):
        self.match_token('KEYWORD', 'CREATE')
        if not self.match_token('KEYWORD', 'VIEW'): return False
        if not self.match_token('IDENT'): return False
        if not self.match_token('KEYWORD', 'AS'): return False
        return self.parse_select_stmt()

    def parse_select_stmt(self):
        self.match_token('KEYWORD', 'SELECT')
        if not self.parse_select_list(): return False
        if not self.match_token('KEYWORD', 'FROM'): return False
        return self.parse_table_ref()

    def parse_select_list(self):
        if not self.match_token('IDENT'): return False
        if self.match_token('COMMA'): return self.parse_select_list()
        return True

    def parse_table_ref(self):
        if self.match_token('OPEN_PAREN'):
            if not self.parse_select_stmt(): return False
            if not self.match_token('CLOSE_PAREN'): return False
            if not self.match_token('KEYWORD', 'AS'): return False
            if not self.match_token('IDENT'): return False
            return True
        return self.match_token('IDENT')

# ==============================================================================
# 3. INTERFACE (Infinite While Loop)
# ==============================================================================
if __name__ == "__main__":
    print("--- 📝 Custom Sign SQL Compiler (Emojis Integrated) Loaded 📝 ---")
    print("MASHWRA: Loop se bahar aane ke liye 'exit' ya 'quit' likhein.\n")
    
    while True:
        print("-" * 50)
        user_input = input("Apni query yahan paste karein: ")
        
        if user_input.strip().lower() in ['exit', 'quit']:
            print("\n👋 Compiler session closed. Allah Hafiz!")
            break
            
        if not user_input.strip(): continue
            
        generated_tokens, error_msg = tokenize(user_input)
        
        if error_msg:
            print("\n❌ [REJECTED]: Lexical Error! Code mein koi galat symbol ya emoji use kiya gaya hai.")
        else:
            display_token_table(generated_tokens)
            compiler_parser = SignGrammarParser(generated_tokens)
            is_valid, final_msg = compiler_parser.validate()
            
            if is_valid:
                print("✅ [ACCEPTED]: Mubarak ho! Aapka code grammar ke rules ke mutabik bilkul sahi hai.")
            else:
                print("❌ [REJECTED]: Syntax Error! Code likhne ka sequence ya rules galat hain.")
        
        print("\nReady for the next query...")
