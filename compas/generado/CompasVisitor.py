# Generated from gramatica/Compas.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .CompasParser import CompasParser
else:
    from CompasParser import CompasParser

# This class defines a complete generic visitor for a parse tree produced by CompasParser.

class CompasVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by CompasParser#programa.
    def visitPrograma(self, ctx:CompasParser.ProgramaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#declaracion.
    def visitDeclaracion(self, ctx:CompasParser.DeclaracionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Titulo.
    def visitTitulo(self, ctx:CompasParser.TituloContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Autor.
    def visitAutor(self, ctx:CompasParser.AutorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Tempo.
    def visitTempo(self, ctx:CompasParser.TempoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Metrica.
    def visitMetrica(self, ctx:CompasParser.MetricaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Tonalidad.
    def visitTonalidad(self, ctx:CompasParser.TonalidadContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#modo.
    def visitModo(self, ctx:CompasParser.ModoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#patron.
    def visitPatron(self, ctx:CompasParser.PatronContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#pista.
    def visitPista(self, ctx:CompasParser.PistaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#bloque.
    def visitBloque(self, ctx:CompasParser.BloqueContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#ElemNota.
    def visitElemNota(self, ctx:CompasParser.ElemNotaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#ElemAcorde.
    def visitElemAcorde(self, ctx:CompasParser.ElemAcordeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#ElemSilencio.
    def visitElemSilencio(self, ctx:CompasParser.ElemSilencioContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Barra.
    def visitBarra(self, ctx:CompasParser.BarraContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Repetir.
    def visitRepetir(self, ctx:CompasParser.RepetirContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Dinamica.
    def visitDinamica(self, ctx:CompasParser.DinamicaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Gradual.
    def visitGradual(self, ctx:CompasParser.GradualContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#ElemTransformacion.
    def visitElemTransformacion(self, ctx:CompasParser.ElemTransformacionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#UsoPatron.
    def visitUsoPatron(self, ctx:CompasParser.UsoPatronContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#nota.
    def visitNota(self, ctx:CompasParser.NotaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#acorde.
    def visitAcorde(self, ctx:CompasParser.AcordeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#notaAcorde.
    def visitNotaAcorde(self, ctx:CompasParser.NotaAcordeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#silencio.
    def visitSilencio(self, ctx:CompasParser.SilencioContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#duracion.
    def visitDuracion(self, ctx:CompasParser.DuracionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#ligadura.
    def visitLigadura(self, ctx:CompasParser.LigaduraContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#valor.
    def visitValor(self, ctx:CompasParser.ValorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#figura.
    def visitFigura(self, ctx:CompasParser.FiguraContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#articulacion.
    def visitArticulacion(self, ctx:CompasParser.ArticulacionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#intensidad.
    def visitIntensidad(self, ctx:CompasParser.IntensidadContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#nivel.
    def visitNivel(self, ctx:CompasParser.NivelContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Transponer.
    def visitTransponer(self, ctx:CompasParser.TransponerContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Retrogradar.
    def visitRetrogradar(self, ctx:CompasParser.RetrogradarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Invertir.
    def visitInvertir(self, ctx:CompasParser.InvertirContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Aumentar.
    def visitAumentar(self, ctx:CompasParser.AumentarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#Disminuir.
    def visitDisminuir(self, ctx:CompasParser.DisminuirContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#MusicaPatron.
    def visitMusicaPatron(self, ctx:CompasParser.MusicaPatronContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#MusicaBloque.
    def visitMusicaBloque(self, ctx:CompasParser.MusicaBloqueContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#MusicaTransformada.
    def visitMusicaTransformada(self, ctx:CompasParser.MusicaTransformadaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by CompasParser#entero.
    def visitEntero(self, ctx:CompasParser.EnteroContext):
        return self.visitChildren(ctx)



del CompasParser