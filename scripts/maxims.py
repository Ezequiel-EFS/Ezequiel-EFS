"""Banco de maximas originais sobre dados, modelos e estatistica (mais de 1.000 frases unicas).
Parte escrita a mao, parte montada por combinacao de listas em que qualquer par faz sentido."""
import random

MANUAL = [
    "Antes de treinar o modelo, desenhe os dados. Eles quase sempre contam algo que a média esconde.",
    "Um modelo sem baseline é só uma opinião com GPU.",
    "Acurácia alta com dado vazado não é conquista, é pegadinha.",
    "Em série temporal, separe o futuro do passado: a validação precisa respeitar a ordem dos dias.",
    "Correlação sugere onde olhar. Só um experimento diz o que causa o quê.",
    "Intervalo de confiança é a parte honesta da previsão.",
    "O melhor modelo é o que roda em produção e continua certo na semana seguinte.",
    "Outlier não é lixo por padrão: às vezes é a única linha que importa.",
    "Toda previsão é uma aposta com margem de erro. Mostre a margem.",
    "Se o resultado parece bom demais, procure o vazamento antes de comemorar.",
    "Média resume, distribuição explica.",
    "Um gráfico bem escolhido vale mais que dez métricas sem contexto.",
    "Dado limpo é dado cuja sujeira você conhece.",
    "Overfitting é decorar a prova em vez de aprender a matéria.",
    "Reprodutibilidade é a diferença entre um experimento e uma lembrança.",
    "Modelo simples e bem validado vence modelo complexo e mal testado.",
    "A pergunta certa economiza mais tempo que o algoritmo mais rápido.",
    "Erro grande em poucos casos pode custar mais que erro pequeno em todos.",
    "Dados faltantes também são dados: pergunte por que faltam.",
    "Não existe previsão sem suposição. Escreva as suas.",
    "Validação cruzada é o ensaio geral antes da estreia em produção.",
    "Um p-valor responde a uma pergunta muito estreita. Leia a pergunta antes da resposta.",
    "Regularização é o freio que mantém o modelo na estrada dos dados.",
    "Estimar é aceitar que a certeza custa mais do que o problema vale.",
    "Monitorar um modelo é tão importante quanto treiná-lo.",
    "O mundo muda, e o modelo envelhece junto se ninguém o reajusta.",
    "Variância explicada não é o mesmo que verdade explicada.",
    "Gradiente descendente é paciência com direção.",
    "Visualizar resíduos é ouvir o que o modelo não consegue dizer.",
    "Um bom experimento nasce de uma hipótese que pode falhar.",
    "Amostra pequena exige humildade grande.",
    "Feature boa é aquela que o modelo teria acesso no dia da previsão.",
    "Quem mede só a média ignora quem está nas pontas.",
    "Documentar a decisão vale tanto quanto versionar o código.",
    "Previsão sem data de validade vira palpite.",
    "Todo modelo erra. O trabalho é saber quanto, onde e por quê.",
]

ANTES_X = ["ajustar hiperparâmetros", "trocar de algoritmo", "empilhar modelos", "comprar mais GPU", "criar novas features",
           "treinar uma rede neural", "comemorar a métrica", "colocar o modelo em produção", "apresentar o resultado",
           "automatizar o pipeline", "publicar o notebook", "escolher a métrica final", "rodar o grid search",
           "ligar o AutoML", "defender a conclusão", "escalar o treinamento", "refinar o modelo", "calcular o intervalo de confiança", "contratar mais dados", "mudar a arquitetura", "concluir qualquer coisa", "subir a primeira versão"]
ANTES_Y = ["olhe a distribuição do alvo", "confira se há vazamento de dados", "compare com um baseline simples",
           "entenda de onde vêm os dados", "cheque os valores faltantes", "plote os resíduos", "defina como o erro será medido",
           "separe treino e teste respeitando o tempo", "converse com quem conhece o problema", "procure duplicatas",
           "leia as primeiras linhas com os próprios olhos", "verifique se a amostra representa a população",
           "escreva a hipótese em uma frase", "veja os piores erros um a um", "garanta que o experimento seja reproduzível", "pergunte quem vai usar a previsão", "confirme que as unidades estão certas", "teste o pipeline com um caso que você já conhece"]

ARMADILHAS = ["o vazamento de dados", "o overfitting", "a correlação espúria", "a amostra viesada", "a métrica errada",
              "o p-hacking", "o viés de sobrevivência", "a média sem desvio", "o dado desbalanceado", "a validação sem ordem temporal",
              "o outlier ignorado", "a feature do futuro", "o gráfico truncado", "o teste repetido até dar certo", "a escala mal ajustada"]
CONSEQ = ["faz o modelo parecer melhor do que é", "só aparece quando o modelo vai para produção", "esconde o erro real atrás de um número bonito",
          "passa despercebido até alguém refazer a conta", "transforma ruído em conclusão", "custa caro depois que a decisão é tomada",
          "pede uma segunda olhada antes de qualquer comemoração", "se corrige com um gráfico a mais e uma pressa a menos",
          "enfraquece a confiança em todo o resto da análise"]

CONTEXTOS = ["previsão de demanda", "série temporal", "classificação com classes raras", "regressão", "teste A/B", "análise exploratória",
             "aprendizado de máquina em produção", "estatística descritiva", "clusterização", "inferência causal", "visão computacional",
             "modelagem de risco", "engenharia de features", "avaliação de modelos", "limpeza de dados", "experimentação"]
PRINCIPIOS = ["meça antes de otimizar", "desconfie do primeiro resultado bom", "documente a decisão, não só o código",
              "compare sempre com algo simples", "mostre a incerteza junto com o número", "valide como o modelo será usado",
              "olhe os dados antes das métricas", "prefira o que dá para explicar quando o ganho é pequeno",
              "guarde a semente aleatória e o ambiente", "pergunte o que acontece quando o modelo erra",
              "trate cada suposição como uma hipótese a testar", "reserve um teste que ninguém tocou", "revise os piores casos, não só a média",
              "prefira uma conclusão modesta e correta a uma grande e frágil"]

MODELOS = ["uma regressão linear", "uma árvore de decisão", "um random forest", "um gradient boosting", "uma rede neural", "um K-Means",
           "uma média móvel", "um modelo sazonal", "um classificador", "uma série suavizada"]
VERDADES = ["é tão bom quanto os dados que recebeu", "só vale se for validado fora da amostra", "precisa de um baseline para fazer sentido",
            "se explica melhor com um gráfico dos erros", "envelhece quando o mundo muda", "merece um intervalo de confiança",
            "falha de formas que a métrica sozinha não mostra", "melhora mais com bons dados do que com mais parâmetros"]


SINTOMAS = ["o erro de treino cai e o de validação sobe", "a métrica melhora de repente sem motivo claro", "o modelo acerta quase tudo no teste",
            "os resíduos mostram um padrão", "a previsão se afasta dos dados reais", "o resultado muda a cada execução",
            "duas variáveis andam sempre juntas", "a classe rara quase não aparece nos dados", "o intervalo de confiança fica enorme",
            "o ganho é só da segunda casa decimal", "um único ponto puxa a reta inteira", "a distribuição tem duas corcovas",
            "o modelo vai bem em média e mal em um grupo"]
ACOES = ["desconfie antes de comemorar", "volte aos dados", "plote antes de concluir", "revise a validação",
         "refaça com outra semente", "pergunte o que mudou", "procure o que o modelo não está vendo", "escreva a hipótese de novo",
         "separe os casos e olhe um por um", "registre o achado, mesmo que seja incômodo", "compare com o baseline", "peça uma segunda opinião"]


def build():
    out = list(MANUAL)
    out += [f"Antes de {x}, {y}." for x in ANTES_X for y in ANTES_Y]
    out += [f"Cuidado com {a}: isso {c}." for a in ARMADILHAS for c in CONSEQ]
    out += [f"Em {c}, {p}." for c in CONTEXTOS for p in PRINCIPIOS]
    out += [f"Quando {x}, {a}." for x in SINTOMAS for a in ACOES]
    out += [f"{m[0].upper() + m[1:]} {v}." for m in MODELOS for v in VERDADES]
    seen, uniq = set(), []
    for q in out:
        if q not in seen:
            seen.add(q)
            uniq.append(q)
    return uniq


POOL = build()


def pick(n, seed):
    rnd = random.Random(seed)
    return rnd.sample(POOL, n)


if __name__ == "__main__":
    print(len(POOL))
    for q in pick(5, 1):
        print("-", q)
