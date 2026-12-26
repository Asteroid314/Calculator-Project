from .errors import *
from .tokens import *
from .constants import *

# Token types that can end a value. A '-' following one of these is subtraction.
ENDS_VALUE = ('INT', 'FLT', 'VAR', 'IMAG', 'RPAREN', 'FACT')
# Non-number token types that can start a value. One directly following a value
# implies multiplication: 2.5X, X(X-1), 2 (3), 3i
STARTS_VALUE = ('VAR', 'IMAG', 'FUNCTION', 'LPAREN')

class Lexer:
    def __init__(self):
        self.expression = None
        self.idx = 0
        self.char = None
        self.tokens = []
        self.variableSetValue = 0
        self.complexMode = False #when True, i is the imaginary unit

    @staticmethod
    def SetExpression(expr : str) -> str:
        '''Performs simple validation on the entered expression'''

        if len(expr) == 0:
            raise InvalidExpressionError("Expression cannot be empty, please enter something")
        elif type(expr) != str:
            raise TypeError("Expression must be entered in the form of a string")
        else:
            return expr

    def IncrementCharacter(self) -> bool:
        '''Increments the index and updates the corresponding character'''

        self.idx += 1
        if self.idx < len(self.expression):
            self.char = self.expression[self.idx]
            return False
        else:
            return True

    def InterpretOperation(self) -> Token:
        '''Encodes an operation based on its type'''

        if self.char not in ARITHMETIC_OPERATORS:
            raise InvalidExpressionError("This character is not in the available syntax", self.idx) #should not occur
        else:
            originalChar = self.char
            self.IncrementCharacter() #causes an incrementation so that the new character is the current
            if originalChar == '/' and self.char == '/': #int division
                tmp = self.char
                self.IncrementCharacter()
                return Token(ARITHMETIC_OPERATORS[originalChar + tmp], '//')
            else:
                return Token(ARITHMETIC_OPERATORS[originalChar], originalChar)
            
    def InterpretBrackets(self) -> Token:
        originalChar = self.char
        if originalChar == '(':
            self.IncrementCharacter()
            return Token('LPAREN', '(')
        elif originalChar == ')':
            self.IncrementCharacter()
            return Token('RPAREN', ')')

    def InterpretMultiChar(self) -> Token:    
        '''This interprets function characters entered into the lexer'''
        result = ''
        start = self.idx
        while (self.char in ALPHABET) and (self.idx < len(self.expression)):
            result += self.char
            self.IncrementCharacter()

        if self.complexMode and result == 'i':
            return Token('IMAG', 'i')

        if result in CONSTANTS:
            if len(self.tokens) > 0 and getattr(self.tokens[-1], 'type') == 'INT': #consider implicit multiplication
                self.tokens.append(Token('MUL', '*'))
            return Token('FLT', CONSTANTS[result])
        elif result in FUNCTIONS_DICT:
            return Token('FUNCTION', FUNCTIONS_DICT[result])
        else:
            raise InvalidExpressionError(f"Unknown function or symbol: {result!r}", start)
        

    def AddToken(self, interpret):
        '''Adds the token that interpret() reads, remembering where it starts in the line'''
        start = self.idx
        token = interpret()
        token.position = start
        if token.type in STARTS_VALUE and self.tokens and self.tokens[-1].type in ENDS_VALUE:
            multiply = Token('MUL', '*') #implicit multiplication
            multiply.position = start
            self.tokens.append(multiply)
        self.tokens.append(token)
    
    def FollowedBy(self, characters): #is the next non-space character one of these?
        j = self.idx
        while j < len(self.expression) and self.expression[j] == ' ':
            j += 1
        return j < len(self.expression) and self.expression[j] in characters
    
    def InterpretConstant(self): #is able to encode integers and floating points
        floating = False
        result = ''
        negative = False
        # Each leading '-' flips the sign, e.g. 4--4 is 4 - (-4). The index check is needed
        # because self.char keeps the last character once the end of the line is reached
        while self.char == '-' and self.idx < len(self.expression):
            negative = not negative
            self.IncrementCharacter()

        while (self.char in INTEGERS or self.char == '.') and (self.idx < len(self.expression)):
            if self.char == '.': #checks for floating point symbol
                if not floating:
                    floating = True
                    result += self.char
                else:
                    raise InvalidExpressionError("This number has incorrect syntax: two floating points", self.idx) #make more specific errors
            else:
                result += self.char

            self.IncrementCharacter()

        #after this has ran, the current char will be the one after the end of number
        
        if result:
            if floating and not negative:
                return Token('FLT', float(result))
            elif floating and negative:
                return Token('FLT', 0 - float(result))
            elif not floating and not negative:
                return Token('INT', int(result))
            elif not floating and negative:
                return Token('INT', 0 - int(result))
            
        elif len(result) == 0 and negative: #caused by an expression like -(8)
            return Token('NEGATE', -1)
        else:
            return Token('WHITELIST', -1) #essentially a useless token. Should be discarded
        
        raise InvalidExpressionError("The expression has been inputted in a malformed way.")
        
    def InterpretVariable(self):
        if self.char != 'X': # Only X is a supported variable
            raise InvalidExpressionError(f"{self.char} is not supported yet, use X", self.idx)
        self.IncrementCharacter()
        return Token('VAR', None)

    def ParseText(self): #iterates over tokens and checks for incorrect syntaxing
        balancedParenthesisCount = 0
        openPositions = []

        while self.idx < len(self.expression):

            while self.char in WHITELISTED:
                self.IncrementCharacter()
                if self.idx >= len(self.expression):
                    break

            # '-' is a negative sign, except after a value, where it is subtraction
            if self.char in INTEGERS or (self.char == '-' and (not self.tokens or self.tokens[-1].type not in ENDS_VALUE)):
                start = self.idx
                resultantToken = self.InterpretConstant()
                if resultantToken.type in ('INT', 'FLT') and resultantToken.value < 0 and self.FollowedBy('^!'):
                    negate = Token('NEGATE', -1)
                    negate.position = start
                    self.tokens.append(negate)
                    resultantToken.value = 0 - resultantToken.value
                if resultantToken.type != 'WHITELIST':
                    resultantToken.position = start
                    self.tokens.append(resultantToken)

            elif self.char in ARITHMETIC_OPERATORS:
                self.AddToken(self.InterpretOperation)

            elif self.char in ALPHABET:
                self.AddToken(self.InterpretMultiChar)
                
            elif self.char in VARIABLES:
                self.AddToken(self.InterpretVariable)

            elif self.char in BRACKETS:
                if self.char == '(':
                    balancedParenthesisCount += 1
                    openPositions.append(self.idx)
                else:
                    balancedParenthesisCount -= 1
                    if openPositions:
                        openPositions.pop()

                if balancedParenthesisCount < 0: #caused by more than one right bracket without a left before it
                    raise InvalidParenthesisError("The parenthesis are ordered incorrectly.", self.idx)
                self.AddToken(self.InterpretBrackets)

            elif self.char not in ALL_TOKENS: #this occurs if the character is truly not in any recognised chars e.g '#'
                raise InvalidExpressionError(f"This character is not in the available syntax: {self.char}", self.idx)


        #this part of the lexer does simple debugging based on incorrect brackets
        if balancedParenthesisCount != 0:
            raise InvalidParenthesisError("The parenthesis do not cancel out", openPositions[-1])

        #add an EOL (End of line) token on the end of the lexed token output
        endToken = Token('EOL', '-1')
        endToken.position = len(self.expression)        
        self.tokens.append(endToken)
        
        return self.tokens

    def ResetInitialise(self, newExpr, complexMode=False): #resets the lexer so that a new line is not affected by a previous one
        self.expression = self.SetExpression(newExpr)
        self.complexMode = complexMode # In complex mode, i is the imaginary unit
        self.idx = 0
        self.char = self.expression[self.idx]
        self.tokens = []