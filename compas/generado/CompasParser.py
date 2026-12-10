# Generated from gramatica/Compas.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,61,224,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,2,13,7,13,
        2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,20,
        7,20,2,21,7,21,1,0,5,0,46,8,0,10,0,12,0,49,9,0,1,0,1,0,1,1,1,1,1,
        1,3,1,56,8,1,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,
        3,2,71,8,2,1,3,1,3,1,4,1,4,1,4,1,4,1,5,1,5,1,5,1,5,1,5,3,5,84,8,
        5,1,5,1,5,1,6,1,6,5,6,90,8,6,10,6,12,6,93,9,6,1,6,1,6,1,7,1,7,1,
        7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,1,7,3,7,112,8,7,1,
        8,1,8,3,8,116,8,8,1,8,5,8,119,8,8,10,8,12,8,122,9,8,1,8,3,8,125,
        8,8,1,8,3,8,128,8,8,1,9,1,9,4,9,132,8,9,11,9,12,9,133,1,9,1,9,3,
        9,138,8,9,1,9,5,9,141,8,9,10,9,12,9,144,9,9,1,9,3,9,147,8,9,1,9,
        3,9,150,8,9,1,10,1,10,3,10,154,8,10,1,11,1,11,3,11,158,8,11,1,11,
        5,11,161,8,11,10,11,12,11,164,9,11,1,12,1,12,1,12,1,13,1,13,1,13,
        1,14,1,14,3,14,174,8,14,1,15,1,15,1,16,1,16,1,17,1,17,1,17,1,18,
        1,18,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,
        1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,1,19,
        1,19,1,19,3,19,212,8,19,1,20,1,20,1,20,3,20,217,8,20,1,21,3,21,220,
        8,21,1,21,1,21,1,21,0,0,22,0,2,4,6,8,10,12,14,16,18,20,22,24,26,
        28,30,32,34,36,38,40,42,0,10,1,0,1,2,1,0,5,6,1,0,9,10,1,0,11,12,
        1,0,20,21,1,0,22,23,1,0,30,34,1,0,35,36,1,0,38,45,1,0,52,53,238,
        0,47,1,0,0,0,2,55,1,0,0,0,4,70,1,0,0,0,6,72,1,0,0,0,8,74,1,0,0,0,
        10,78,1,0,0,0,12,87,1,0,0,0,14,111,1,0,0,0,16,113,1,0,0,0,18,129,
        1,0,0,0,20,151,1,0,0,0,22,155,1,0,0,0,24,165,1,0,0,0,26,168,1,0,
        0,0,28,171,1,0,0,0,30,175,1,0,0,0,32,177,1,0,0,0,34,179,1,0,0,0,
        36,182,1,0,0,0,38,211,1,0,0,0,40,216,1,0,0,0,42,219,1,0,0,0,44,46,
        3,2,1,0,45,44,1,0,0,0,46,49,1,0,0,0,47,45,1,0,0,0,47,48,1,0,0,0,
        48,50,1,0,0,0,49,47,1,0,0,0,50,51,5,0,0,1,51,1,1,0,0,0,52,56,3,4,
        2,0,53,56,3,8,4,0,54,56,3,10,5,0,55,52,1,0,0,0,55,53,1,0,0,0,55,
        54,1,0,0,0,56,3,1,0,0,0,57,58,7,0,0,0,58,71,5,57,0,0,59,60,5,3,0,
        0,60,71,5,57,0,0,61,62,5,4,0,0,62,71,5,56,0,0,63,64,7,1,0,0,64,65,
        5,56,0,0,65,66,5,7,0,0,66,71,5,56,0,0,67,68,5,8,0,0,68,69,5,55,0,
        0,69,71,3,6,3,0,70,57,1,0,0,0,70,59,1,0,0,0,70,61,1,0,0,0,70,63,
        1,0,0,0,70,67,1,0,0,0,71,5,1,0,0,0,72,73,7,2,0,0,73,7,1,0,0,0,74,
        75,7,3,0,0,75,76,5,58,0,0,76,77,3,12,6,0,77,9,1,0,0,0,78,79,5,13,
        0,0,79,83,5,58,0,0,80,81,5,14,0,0,81,82,5,58,0,0,82,84,5,15,0,0,
        83,80,1,0,0,0,83,84,1,0,0,0,84,85,1,0,0,0,85,86,3,12,6,0,86,11,1,
        0,0,0,87,91,5,16,0,0,88,90,3,14,7,0,89,88,1,0,0,0,90,93,1,0,0,0,
        91,89,1,0,0,0,91,92,1,0,0,0,92,94,1,0,0,0,93,91,1,0,0,0,94,95,5,
        17,0,0,95,13,1,0,0,0,96,112,3,16,8,0,97,112,3,18,9,0,98,112,3,22,
        11,0,99,112,5,18,0,0,100,101,5,19,0,0,101,102,5,56,0,0,102,112,3,
        12,6,0,103,104,7,4,0,0,104,112,3,36,18,0,105,106,7,5,0,0,106,107,
        3,36,18,0,107,108,3,12,6,0,108,112,1,0,0,0,109,112,3,38,19,0,110,
        112,5,58,0,0,111,96,1,0,0,0,111,97,1,0,0,0,111,98,1,0,0,0,111,99,
        1,0,0,0,111,100,1,0,0,0,111,103,1,0,0,0,111,105,1,0,0,0,111,109,
        1,0,0,0,111,110,1,0,0,0,112,15,1,0,0,0,113,115,5,54,0,0,114,116,
        3,24,12,0,115,114,1,0,0,0,115,116,1,0,0,0,116,120,1,0,0,0,117,119,
        3,26,13,0,118,117,1,0,0,0,119,122,1,0,0,0,120,118,1,0,0,0,120,121,
        1,0,0,0,121,124,1,0,0,0,122,120,1,0,0,0,123,125,3,32,16,0,124,123,
        1,0,0,0,124,125,1,0,0,0,125,127,1,0,0,0,126,128,3,34,17,0,127,126,
        1,0,0,0,127,128,1,0,0,0,128,17,1,0,0,0,129,131,5,24,0,0,130,132,
        3,20,10,0,131,130,1,0,0,0,132,133,1,0,0,0,133,131,1,0,0,0,133,134,
        1,0,0,0,134,135,1,0,0,0,135,137,5,25,0,0,136,138,3,24,12,0,137,136,
        1,0,0,0,137,138,1,0,0,0,138,142,1,0,0,0,139,141,3,26,13,0,140,139,
        1,0,0,0,141,144,1,0,0,0,142,140,1,0,0,0,142,143,1,0,0,0,143,146,
        1,0,0,0,144,142,1,0,0,0,145,147,3,32,16,0,146,145,1,0,0,0,146,147,
        1,0,0,0,147,149,1,0,0,0,148,150,3,34,17,0,149,148,1,0,0,0,149,150,
        1,0,0,0,150,19,1,0,0,0,151,153,5,54,0,0,152,154,3,34,17,0,153,152,
        1,0,0,0,153,154,1,0,0,0,154,21,1,0,0,0,155,157,5,26,0,0,156,158,
        3,24,12,0,157,156,1,0,0,0,157,158,1,0,0,0,158,162,1,0,0,0,159,161,
        3,26,13,0,160,159,1,0,0,0,161,164,1,0,0,0,162,160,1,0,0,0,162,163,
        1,0,0,0,163,23,1,0,0,0,164,162,1,0,0,0,165,166,5,27,0,0,166,167,
        3,28,14,0,167,25,1,0,0,0,168,169,5,28,0,0,169,170,3,28,14,0,170,
        27,1,0,0,0,171,173,3,30,15,0,172,174,5,29,0,0,173,172,1,0,0,0,173,
        174,1,0,0,0,174,29,1,0,0,0,175,176,7,6,0,0,176,31,1,0,0,0,177,178,
        7,7,0,0,178,33,1,0,0,0,179,180,5,37,0,0,180,181,5,56,0,0,181,35,
        1,0,0,0,182,183,7,8,0,0,183,37,1,0,0,0,184,185,5,46,0,0,185,186,
        5,14,0,0,186,187,3,40,20,0,187,188,5,47,0,0,188,189,3,42,21,0,189,
        190,5,15,0,0,190,212,1,0,0,0,191,192,5,48,0,0,192,193,5,14,0,0,193,
        194,3,40,20,0,194,195,5,15,0,0,195,212,1,0,0,0,196,197,5,49,0,0,
        197,198,5,14,0,0,198,199,3,40,20,0,199,200,5,15,0,0,200,212,1,0,
        0,0,201,202,5,50,0,0,202,203,5,14,0,0,203,204,3,40,20,0,204,205,
        5,15,0,0,205,212,1,0,0,0,206,207,5,51,0,0,207,208,5,14,0,0,208,209,
        3,40,20,0,209,210,5,15,0,0,210,212,1,0,0,0,211,184,1,0,0,0,211,191,
        1,0,0,0,211,196,1,0,0,0,211,201,1,0,0,0,211,206,1,0,0,0,212,39,1,
        0,0,0,213,217,5,58,0,0,214,217,3,12,6,0,215,217,3,38,19,0,216,213,
        1,0,0,0,216,214,1,0,0,0,216,215,1,0,0,0,217,41,1,0,0,0,218,220,7,
        9,0,0,219,218,1,0,0,0,219,220,1,0,0,0,220,221,1,0,0,0,221,222,5,
        56,0,0,222,43,1,0,0,0,22,47,55,70,83,91,111,115,120,124,127,133,
        137,142,146,149,153,157,162,173,211,216,219
    ]

class CompasParser ( Parser ):

    grammarFileName = "Compas.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'titulo'", "'t\\u00EDtulo'", "'autor'", 
                     "'tempo'", "'compas'", "'comp\\u00E1s'", "'/'", "'tonalidad'", 
                     "'mayor'", "'menor'", "'patron'", "'patr\\u00F3n'", 
                     "'pista'", "'('", "')'", "'{'", "'}'", "'|'", "'repetir'", 
                     "'dinamica'", "'din\\u00E1mica'", "'crescendo'", "'diminuendo'", 
                     "'['", "']'", "'silencio'", "':'", "'~'", "'.'", "'redonda'", 
                     "'blanca'", "'negra'", "'corchea'", "'semicorchea'", 
                     "'>'", "'^'", "'@'", "'ppp'", "'pp'", "'p'", "'mp'", 
                     "'mf'", "'f'", "'ff'", "'fff'", "'transponer'", "','", 
                     "'retrogradar'", "'invertir'", "'aumentar'", "'disminuir'", 
                     "'+'", "'-'" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "ALTURA", "TONICA", "NUM", 
                      "CADENA", "ID", "COMENTARIO_LINEA", "COMENTARIO_BLOQUE", 
                      "ESPACIO" ]

    RULE_programa = 0
    RULE_declaracion = 1
    RULE_configuracion = 2
    RULE_modo = 3
    RULE_patron = 4
    RULE_pista = 5
    RULE_bloque = 6
    RULE_elemento = 7
    RULE_nota = 8
    RULE_acorde = 9
    RULE_notaAcorde = 10
    RULE_silencio = 11
    RULE_duracion = 12
    RULE_ligadura = 13
    RULE_valor = 14
    RULE_figura = 15
    RULE_articulacion = 16
    RULE_intensidad = 17
    RULE_nivel = 18
    RULE_transformacion = 19
    RULE_musica = 20
    RULE_entero = 21

    ruleNames =  [ "programa", "declaracion", "configuracion", "modo", "patron", 
                   "pista", "bloque", "elemento", "nota", "acorde", "notaAcorde", 
                   "silencio", "duracion", "ligadura", "valor", "figura", 
                   "articulacion", "intensidad", "nivel", "transformacion", 
                   "musica", "entero" ]

    EOF = Token.EOF
    T__0=1
    T__1=2
    T__2=3
    T__3=4
    T__4=5
    T__5=6
    T__6=7
    T__7=8
    T__8=9
    T__9=10
    T__10=11
    T__11=12
    T__12=13
    T__13=14
    T__14=15
    T__15=16
    T__16=17
    T__17=18
    T__18=19
    T__19=20
    T__20=21
    T__21=22
    T__22=23
    T__23=24
    T__24=25
    T__25=26
    T__26=27
    T__27=28
    T__28=29
    T__29=30
    T__30=31
    T__31=32
    T__32=33
    T__33=34
    T__34=35
    T__35=36
    T__36=37
    T__37=38
    T__38=39
    T__39=40
    T__40=41
    T__41=42
    T__42=43
    T__43=44
    T__44=45
    T__45=46
    T__46=47
    T__47=48
    T__48=49
    T__49=50
    T__50=51
    T__51=52
    T__52=53
    ALTURA=54
    TONICA=55
    NUM=56
    CADENA=57
    ID=58
    COMENTARIO_LINEA=59
    COMENTARIO_BLOQUE=60
    ESPACIO=61

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ProgramaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def EOF(self):
            return self.getToken(CompasParser.EOF, 0)

        def declaracion(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.DeclaracionContext)
            else:
                return self.getTypedRuleContext(CompasParser.DeclaracionContext,i)


        def getRuleIndex(self):
            return CompasParser.RULE_programa

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPrograma" ):
                return visitor.visitPrograma(self)
            else:
                return visitor.visitChildren(self)




    def programa(self):

        localctx = CompasParser.ProgramaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_programa)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 47
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 14718) != 0):
                self.state = 44
                self.declaracion()
                self.state = 49
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 50
            self.match(CompasParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class DeclaracionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def configuracion(self):
            return self.getTypedRuleContext(CompasParser.ConfiguracionContext,0)


        def patron(self):
            return self.getTypedRuleContext(CompasParser.PatronContext,0)


        def pista(self):
            return self.getTypedRuleContext(CompasParser.PistaContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_declaracion

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDeclaracion" ):
                return visitor.visitDeclaracion(self)
            else:
                return visitor.visitChildren(self)




    def declaracion(self):

        localctx = CompasParser.DeclaracionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_declaracion)
        try:
            self.state = 55
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1, 2, 3, 4, 5, 6, 8]:
                self.enterOuterAlt(localctx, 1)
                self.state = 52
                self.configuracion()
                pass
            elif token in [11, 12]:
                self.enterOuterAlt(localctx, 2)
                self.state = 53
                self.patron()
                pass
            elif token in [13]:
                self.enterOuterAlt(localctx, 3)
                self.state = 54
                self.pista()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ConfiguracionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_configuracion

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class MetricaContext(ConfiguracionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ConfiguracionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def NUM(self, i:int=None):
            if i is None:
                return self.getTokens(CompasParser.NUM)
            else:
                return self.getToken(CompasParser.NUM, i)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitMetrica" ):
                return visitor.visitMetrica(self)
            else:
                return visitor.visitChildren(self)


    class TonalidadContext(ConfiguracionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ConfiguracionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def TONICA(self):
            return self.getToken(CompasParser.TONICA, 0)
        def modo(self):
            return self.getTypedRuleContext(CompasParser.ModoContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTonalidad" ):
                return visitor.visitTonalidad(self)
            else:
                return visitor.visitChildren(self)


    class TempoContext(ConfiguracionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ConfiguracionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def NUM(self):
            return self.getToken(CompasParser.NUM, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTempo" ):
                return visitor.visitTempo(self)
            else:
                return visitor.visitChildren(self)


    class AutorContext(ConfiguracionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ConfiguracionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def CADENA(self):
            return self.getToken(CompasParser.CADENA, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAutor" ):
                return visitor.visitAutor(self)
            else:
                return visitor.visitChildren(self)


    class TituloContext(ConfiguracionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ConfiguracionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def CADENA(self):
            return self.getToken(CompasParser.CADENA, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTitulo" ):
                return visitor.visitTitulo(self)
            else:
                return visitor.visitChildren(self)



    def configuracion(self):

        localctx = CompasParser.ConfiguracionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_configuracion)
        self._la = 0 # Token type
        try:
            self.state = 70
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1, 2]:
                localctx = CompasParser.TituloContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 57
                _la = self._input.LA(1)
                if not(_la==1 or _la==2):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 58
                self.match(CompasParser.CADENA)
                pass
            elif token in [3]:
                localctx = CompasParser.AutorContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 59
                self.match(CompasParser.T__2)
                self.state = 60
                self.match(CompasParser.CADENA)
                pass
            elif token in [4]:
                localctx = CompasParser.TempoContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 61
                self.match(CompasParser.T__3)
                self.state = 62
                self.match(CompasParser.NUM)
                pass
            elif token in [5, 6]:
                localctx = CompasParser.MetricaContext(self, localctx)
                self.enterOuterAlt(localctx, 4)
                self.state = 63
                _la = self._input.LA(1)
                if not(_la==5 or _la==6):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 64
                self.match(CompasParser.NUM)
                self.state = 65
                self.match(CompasParser.T__6)
                self.state = 66
                self.match(CompasParser.NUM)
                pass
            elif token in [8]:
                localctx = CompasParser.TonalidadContext(self, localctx)
                self.enterOuterAlt(localctx, 5)
                self.state = 67
                self.match(CompasParser.T__7)
                self.state = 68
                self.match(CompasParser.TONICA)
                self.state = 69
                self.modo()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ModoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_modo

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitModo" ):
                return visitor.visitModo(self)
            else:
                return visitor.visitChildren(self)




    def modo(self):

        localctx = CompasParser.ModoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_modo)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 72
            _la = self._input.LA(1)
            if not(_la==9 or _la==10):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PatronContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def ID(self):
            return self.getToken(CompasParser.ID, 0)

        def bloque(self):
            return self.getTypedRuleContext(CompasParser.BloqueContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_patron

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPatron" ):
                return visitor.visitPatron(self)
            else:
                return visitor.visitChildren(self)




    def patron(self):

        localctx = CompasParser.PatronContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_patron)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 74
            _la = self._input.LA(1)
            if not(_la==11 or _la==12):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
            self.state = 75
            self.match(CompasParser.ID)
            self.state = 76
            self.bloque()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PistaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser
            self.instrumento = None # Token

        def ID(self, i:int=None):
            if i is None:
                return self.getTokens(CompasParser.ID)
            else:
                return self.getToken(CompasParser.ID, i)

        def bloque(self):
            return self.getTypedRuleContext(CompasParser.BloqueContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_pista

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPista" ):
                return visitor.visitPista(self)
            else:
                return visitor.visitChildren(self)




    def pista(self):

        localctx = CompasParser.PistaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_pista)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 78
            self.match(CompasParser.T__12)
            self.state = 79
            self.match(CompasParser.ID)
            self.state = 83
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==14:
                self.state = 80
                self.match(CompasParser.T__13)
                self.state = 81
                localctx.instrumento = self.match(CompasParser.ID)
                self.state = 82
                self.match(CompasParser.T__14)


            self.state = 85
            self.bloque()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class BloqueContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def elemento(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.ElementoContext)
            else:
                return self.getTypedRuleContext(CompasParser.ElementoContext,i)


        def getRuleIndex(self):
            return CompasParser.RULE_bloque

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitBloque" ):
                return visitor.visitBloque(self)
            else:
                return visitor.visitChildren(self)




    def bloque(self):

        localctx = CompasParser.BloqueContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_bloque)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 87
            self.match(CompasParser.T__15)
            self.state = 91
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 310537268156432384) != 0):
                self.state = 88
                self.elemento()
                self.state = 93
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 94
            self.match(CompasParser.T__16)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ElementoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_elemento

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class ElemTransformacionContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def transformacion(self):
            return self.getTypedRuleContext(CompasParser.TransformacionContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitElemTransformacion" ):
                return visitor.visitElemTransformacion(self)
            else:
                return visitor.visitChildren(self)


    class RepetirContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def NUM(self):
            return self.getToken(CompasParser.NUM, 0)
        def bloque(self):
            return self.getTypedRuleContext(CompasParser.BloqueContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRepetir" ):
                return visitor.visitRepetir(self)
            else:
                return visitor.visitChildren(self)


    class GradualContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.tipo = None # Token
            self.copyFrom(ctx)

        def nivel(self):
            return self.getTypedRuleContext(CompasParser.NivelContext,0)

        def bloque(self):
            return self.getTypedRuleContext(CompasParser.BloqueContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitGradual" ):
                return visitor.visitGradual(self)
            else:
                return visitor.visitChildren(self)


    class UsoPatronContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def ID(self):
            return self.getToken(CompasParser.ID, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitUsoPatron" ):
                return visitor.visitUsoPatron(self)
            else:
                return visitor.visitChildren(self)


    class ElemNotaContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def nota(self):
            return self.getTypedRuleContext(CompasParser.NotaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitElemNota" ):
                return visitor.visitElemNota(self)
            else:
                return visitor.visitChildren(self)


    class BarraContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitBarra" ):
                return visitor.visitBarra(self)
            else:
                return visitor.visitChildren(self)


    class ElemSilencioContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def silencio(self):
            return self.getTypedRuleContext(CompasParser.SilencioContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitElemSilencio" ):
                return visitor.visitElemSilencio(self)
            else:
                return visitor.visitChildren(self)


    class ElemAcordeContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def acorde(self):
            return self.getTypedRuleContext(CompasParser.AcordeContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitElemAcorde" ):
                return visitor.visitElemAcorde(self)
            else:
                return visitor.visitChildren(self)


    class DinamicaContext(ElementoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.ElementoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def nivel(self):
            return self.getTypedRuleContext(CompasParser.NivelContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDinamica" ):
                return visitor.visitDinamica(self)
            else:
                return visitor.visitChildren(self)



    def elemento(self):

        localctx = CompasParser.ElementoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 14, self.RULE_elemento)
        self._la = 0 # Token type
        try:
            self.state = 111
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [54]:
                localctx = CompasParser.ElemNotaContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 96
                self.nota()
                pass
            elif token in [24]:
                localctx = CompasParser.ElemAcordeContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 97
                self.acorde()
                pass
            elif token in [26]:
                localctx = CompasParser.ElemSilencioContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 98
                self.silencio()
                pass
            elif token in [18]:
                localctx = CompasParser.BarraContext(self, localctx)
                self.enterOuterAlt(localctx, 4)
                self.state = 99
                self.match(CompasParser.T__17)
                pass
            elif token in [19]:
                localctx = CompasParser.RepetirContext(self, localctx)
                self.enterOuterAlt(localctx, 5)
                self.state = 100
                self.match(CompasParser.T__18)
                self.state = 101
                self.match(CompasParser.NUM)
                self.state = 102
                self.bloque()
                pass
            elif token in [20, 21]:
                localctx = CompasParser.DinamicaContext(self, localctx)
                self.enterOuterAlt(localctx, 6)
                self.state = 103
                _la = self._input.LA(1)
                if not(_la==20 or _la==21):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 104
                self.nivel()
                pass
            elif token in [22, 23]:
                localctx = CompasParser.GradualContext(self, localctx)
                self.enterOuterAlt(localctx, 7)
                self.state = 105
                localctx.tipo = self._input.LT(1)
                _la = self._input.LA(1)
                if not(_la==22 or _la==23):
                    localctx.tipo = self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 106
                self.nivel()
                self.state = 107
                self.bloque()
                pass
            elif token in [46, 48, 49, 50, 51]:
                localctx = CompasParser.ElemTransformacionContext(self, localctx)
                self.enterOuterAlt(localctx, 8)
                self.state = 109
                self.transformacion()
                pass
            elif token in [58]:
                localctx = CompasParser.UsoPatronContext(self, localctx)
                self.enterOuterAlt(localctx, 9)
                self.state = 110
                self.match(CompasParser.ID)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class NotaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def ALTURA(self):
            return self.getToken(CompasParser.ALTURA, 0)

        def duracion(self):
            return self.getTypedRuleContext(CompasParser.DuracionContext,0)


        def ligadura(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.LigaduraContext)
            else:
                return self.getTypedRuleContext(CompasParser.LigaduraContext,i)


        def articulacion(self):
            return self.getTypedRuleContext(CompasParser.ArticulacionContext,0)


        def intensidad(self):
            return self.getTypedRuleContext(CompasParser.IntensidadContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_nota

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNota" ):
                return visitor.visitNota(self)
            else:
                return visitor.visitChildren(self)




    def nota(self):

        localctx = CompasParser.NotaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 16, self.RULE_nota)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 113
            self.match(CompasParser.ALTURA)
            self.state = 115
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==27:
                self.state = 114
                self.duracion()


            self.state = 120
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==28:
                self.state = 117
                self.ligadura()
                self.state = 122
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 124
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==35 or _la==36:
                self.state = 123
                self.articulacion()


            self.state = 127
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==37:
                self.state = 126
                self.intensidad()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class AcordeContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def notaAcorde(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.NotaAcordeContext)
            else:
                return self.getTypedRuleContext(CompasParser.NotaAcordeContext,i)


        def duracion(self):
            return self.getTypedRuleContext(CompasParser.DuracionContext,0)


        def ligadura(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.LigaduraContext)
            else:
                return self.getTypedRuleContext(CompasParser.LigaduraContext,i)


        def articulacion(self):
            return self.getTypedRuleContext(CompasParser.ArticulacionContext,0)


        def intensidad(self):
            return self.getTypedRuleContext(CompasParser.IntensidadContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_acorde

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAcorde" ):
                return visitor.visitAcorde(self)
            else:
                return visitor.visitChildren(self)




    def acorde(self):

        localctx = CompasParser.AcordeContext(self, self._ctx, self.state)
        self.enterRule(localctx, 18, self.RULE_acorde)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 129
            self.match(CompasParser.T__23)
            self.state = 131 
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while True:
                self.state = 130
                self.notaAcorde()
                self.state = 133 
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if not (_la==54):
                    break

            self.state = 135
            self.match(CompasParser.T__24)
            self.state = 137
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==27:
                self.state = 136
                self.duracion()


            self.state = 142
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==28:
                self.state = 139
                self.ligadura()
                self.state = 144
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 146
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==35 or _la==36:
                self.state = 145
                self.articulacion()


            self.state = 149
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==37:
                self.state = 148
                self.intensidad()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class NotaAcordeContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def ALTURA(self):
            return self.getToken(CompasParser.ALTURA, 0)

        def intensidad(self):
            return self.getTypedRuleContext(CompasParser.IntensidadContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_notaAcorde

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNotaAcorde" ):
                return visitor.visitNotaAcorde(self)
            else:
                return visitor.visitChildren(self)




    def notaAcorde(self):

        localctx = CompasParser.NotaAcordeContext(self, self._ctx, self.state)
        self.enterRule(localctx, 20, self.RULE_notaAcorde)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 151
            self.match(CompasParser.ALTURA)
            self.state = 153
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==37:
                self.state = 152
                self.intensidad()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class SilencioContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def duracion(self):
            return self.getTypedRuleContext(CompasParser.DuracionContext,0)


        def ligadura(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CompasParser.LigaduraContext)
            else:
                return self.getTypedRuleContext(CompasParser.LigaduraContext,i)


        def getRuleIndex(self):
            return CompasParser.RULE_silencio

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitSilencio" ):
                return visitor.visitSilencio(self)
            else:
                return visitor.visitChildren(self)




    def silencio(self):

        localctx = CompasParser.SilencioContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_silencio)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 155
            self.match(CompasParser.T__25)
            self.state = 157
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==27:
                self.state = 156
                self.duracion()


            self.state = 162
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==28:
                self.state = 159
                self.ligadura()
                self.state = 164
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class DuracionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def valor(self):
            return self.getTypedRuleContext(CompasParser.ValorContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_duracion

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDuracion" ):
                return visitor.visitDuracion(self)
            else:
                return visitor.visitChildren(self)




    def duracion(self):

        localctx = CompasParser.DuracionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 24, self.RULE_duracion)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 165
            self.match(CompasParser.T__26)
            self.state = 166
            self.valor()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class LigaduraContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def valor(self):
            return self.getTypedRuleContext(CompasParser.ValorContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_ligadura

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitLigadura" ):
                return visitor.visitLigadura(self)
            else:
                return visitor.visitChildren(self)




    def ligadura(self):

        localctx = CompasParser.LigaduraContext(self, self._ctx, self.state)
        self.enterRule(localctx, 26, self.RULE_ligadura)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 168
            self.match(CompasParser.T__27)
            self.state = 169
            self.valor()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ValorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser
            self.puntillo = None # Token

        def figura(self):
            return self.getTypedRuleContext(CompasParser.FiguraContext,0)


        def getRuleIndex(self):
            return CompasParser.RULE_valor

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitValor" ):
                return visitor.visitValor(self)
            else:
                return visitor.visitChildren(self)




    def valor(self):

        localctx = CompasParser.ValorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 28, self.RULE_valor)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 171
            self.figura()
            self.state = 173
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==29:
                self.state = 172
                localctx.puntillo = self.match(CompasParser.T__28)


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class FiguraContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_figura

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitFigura" ):
                return visitor.visitFigura(self)
            else:
                return visitor.visitChildren(self)




    def figura(self):

        localctx = CompasParser.FiguraContext(self, self._ctx, self.state)
        self.enterRule(localctx, 30, self.RULE_figura)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 175
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 33285996544) != 0)):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArticulacionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_articulacion

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitArticulacion" ):
                return visitor.visitArticulacion(self)
            else:
                return visitor.visitChildren(self)




    def articulacion(self):

        localctx = CompasParser.ArticulacionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 32, self.RULE_articulacion)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 177
            _la = self._input.LA(1)
            if not(_la==35 or _la==36):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class IntensidadContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NUM(self):
            return self.getToken(CompasParser.NUM, 0)

        def getRuleIndex(self):
            return CompasParser.RULE_intensidad

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitIntensidad" ):
                return visitor.visitIntensidad(self)
            else:
                return visitor.visitChildren(self)




    def intensidad(self):

        localctx = CompasParser.IntensidadContext(self, self._ctx, self.state)
        self.enterRule(localctx, 34, self.RULE_intensidad)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 179
            self.match(CompasParser.T__36)
            self.state = 180
            self.match(CompasParser.NUM)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class NivelContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_nivel

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNivel" ):
                return visitor.visitNivel(self)
            else:
                return visitor.visitChildren(self)




    def nivel(self):

        localctx = CompasParser.NivelContext(self, self._ctx, self.state)
        self.enterRule(localctx, 36, self.RULE_nivel)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 182
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 70093866270720) != 0)):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TransformacionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_transformacion

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class RetrogradarContext(TransformacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.TransformacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def musica(self):
            return self.getTypedRuleContext(CompasParser.MusicaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRetrogradar" ):
                return visitor.visitRetrogradar(self)
            else:
                return visitor.visitChildren(self)


    class TransponerContext(TransformacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.TransformacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def musica(self):
            return self.getTypedRuleContext(CompasParser.MusicaContext,0)

        def entero(self):
            return self.getTypedRuleContext(CompasParser.EnteroContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTransponer" ):
                return visitor.visitTransponer(self)
            else:
                return visitor.visitChildren(self)


    class AumentarContext(TransformacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.TransformacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def musica(self):
            return self.getTypedRuleContext(CompasParser.MusicaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAumentar" ):
                return visitor.visitAumentar(self)
            else:
                return visitor.visitChildren(self)


    class DisminuirContext(TransformacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.TransformacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def musica(self):
            return self.getTypedRuleContext(CompasParser.MusicaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDisminuir" ):
                return visitor.visitDisminuir(self)
            else:
                return visitor.visitChildren(self)


    class InvertirContext(TransformacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.TransformacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def musica(self):
            return self.getTypedRuleContext(CompasParser.MusicaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitInvertir" ):
                return visitor.visitInvertir(self)
            else:
                return visitor.visitChildren(self)



    def transformacion(self):

        localctx = CompasParser.TransformacionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 38, self.RULE_transformacion)
        try:
            self.state = 211
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [46]:
                localctx = CompasParser.TransponerContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 184
                self.match(CompasParser.T__45)
                self.state = 185
                self.match(CompasParser.T__13)
                self.state = 186
                self.musica()
                self.state = 187
                self.match(CompasParser.T__46)
                self.state = 188
                self.entero()
                self.state = 189
                self.match(CompasParser.T__14)
                pass
            elif token in [48]:
                localctx = CompasParser.RetrogradarContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 191
                self.match(CompasParser.T__47)
                self.state = 192
                self.match(CompasParser.T__13)
                self.state = 193
                self.musica()
                self.state = 194
                self.match(CompasParser.T__14)
                pass
            elif token in [49]:
                localctx = CompasParser.InvertirContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 196
                self.match(CompasParser.T__48)
                self.state = 197
                self.match(CompasParser.T__13)
                self.state = 198
                self.musica()
                self.state = 199
                self.match(CompasParser.T__14)
                pass
            elif token in [50]:
                localctx = CompasParser.AumentarContext(self, localctx)
                self.enterOuterAlt(localctx, 4)
                self.state = 201
                self.match(CompasParser.T__49)
                self.state = 202
                self.match(CompasParser.T__13)
                self.state = 203
                self.musica()
                self.state = 204
                self.match(CompasParser.T__14)
                pass
            elif token in [51]:
                localctx = CompasParser.DisminuirContext(self, localctx)
                self.enterOuterAlt(localctx, 5)
                self.state = 206
                self.match(CompasParser.T__50)
                self.state = 207
                self.match(CompasParser.T__13)
                self.state = 208
                self.musica()
                self.state = 209
                self.match(CompasParser.T__14)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class MusicaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CompasParser.RULE_musica

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class MusicaBloqueContext(MusicaContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.MusicaContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def bloque(self):
            return self.getTypedRuleContext(CompasParser.BloqueContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitMusicaBloque" ):
                return visitor.visitMusicaBloque(self)
            else:
                return visitor.visitChildren(self)


    class MusicaTransformadaContext(MusicaContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.MusicaContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def transformacion(self):
            return self.getTypedRuleContext(CompasParser.TransformacionContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitMusicaTransformada" ):
                return visitor.visitMusicaTransformada(self)
            else:
                return visitor.visitChildren(self)


    class MusicaPatronContext(MusicaContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CompasParser.MusicaContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def ID(self):
            return self.getToken(CompasParser.ID, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitMusicaPatron" ):
                return visitor.visitMusicaPatron(self)
            else:
                return visitor.visitChildren(self)



    def musica(self):

        localctx = CompasParser.MusicaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 40, self.RULE_musica)
        try:
            self.state = 216
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [58]:
                localctx = CompasParser.MusicaPatronContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 213
                self.match(CompasParser.ID)
                pass
            elif token in [16]:
                localctx = CompasParser.MusicaBloqueContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 214
                self.bloque()
                pass
            elif token in [46, 48, 49, 50, 51]:
                localctx = CompasParser.MusicaTransformadaContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 215
                self.transformacion()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class EnteroContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser
            self.signo = None # Token

        def NUM(self):
            return self.getToken(CompasParser.NUM, 0)

        def getRuleIndex(self):
            return CompasParser.RULE_entero

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitEntero" ):
                return visitor.visitEntero(self)
            else:
                return visitor.visitChildren(self)




    def entero(self):

        localctx = CompasParser.EnteroContext(self, self._ctx, self.state)
        self.enterRule(localctx, 42, self.RULE_entero)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 219
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==52 or _la==53:
                self.state = 218
                localctx.signo = self._input.LT(1)
                _la = self._input.LA(1)
                if not(_la==52 or _la==53):
                    localctx.signo = self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()


            self.state = 221
            self.match(CompasParser.NUM)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





