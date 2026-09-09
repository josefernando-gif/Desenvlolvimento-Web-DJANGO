from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Avg, Max, Min, Q
from django.shortcuts import redirect, render

# IMPORTANTE: Verifique no seu arquivo models.py se o nome correto do modelo
# é 'Nota' ou 'NotaCidade'. Ajuste a importação abaixo conforme o seu arquivo.
from .models import Nota


# 1. VIEW DA PÁGINA INICIAL (Com busca, filtros, paginação e estatísticas)
def home(request):
    notas = Nota.objects.all()

    # Captura os campos de digitação enviados por método GET (filtros)
    busca = request.GET.get("busca", "").strip()
    cidade = request.GET.get("cidade", "").strip()
    curso = request.GET.get("curso", "").strip()
    ordem = request.GET.get("ordem", "nota_desc")

    # Aplica os filtros baseados na digitação do usuário
    if busca:
        notas = notas.filter(
            Q(nome__icontains=busca)
            | Q(cidade__icontains=busca)
            | Q(curso__icontains=busca)
        )

    if cidade:
        notas = notas.filter(cidade=cidade)

    if curso:
        notas = notas.filter(curso=curso)

    # Ordenação dos resultados
    if ordem == "nota_asc":
        notas = notas.order_by("nota", "nome")
    elif ordem == "nome":
        notas = notas.order_by("nome")
    else:
        notas = notas.order_by("-nota", "nome")

    # Listas para alimentar os filtros do tipo Select (Dropdown)
    cidades = (
        Nota.objects.values_list("cidade", flat=True)
        .distinct()
        .order_by("cidade")
    )
    cursos = (
        Nota.objects.values_list("curso", flat=True)
        .exclude(curso="")
        .distinct()
        .order_by("curso")
    )

    # Cálculos estatísticos
    stats = notas.aggregate(
        media=Avg("nota"),
        maior=Max("nota"),
        menor=Min("nota"),
    )

    # Lista dos top 10 baseados no filtro atual
    top = list(notas.order_by("-nota")[:10].values("nome", "nota", "cidade"))

    # Paginação (20 itens por página)
    paginator = Paginator(notas, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "cidades": cidades,
        "cursos": cursos,
        "busca": busca,
        "cidade_selecionada": cidade,
        "curso_selecionado": curso,
        "ordem": ordem,
        "stats": stats,
        "top": top,
    }
    return render(request, "notas/home.html", context)


# 2. VIEW DE CADASTRO DE NOVOS USUÁRIOS (SISTEMA)
def cadastro(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")  # Certifique-se de ter a rota nomeada 'login' no urls.py
    else:
        form = UserCreationForm()

    return render(request, "registration/cadastro.html", {"form": form})


# 3. VIEW PARA ESCREVER/SALVAR UMA NOVA NOTA NO BANCO DE DADOS
@login_required
def escrever_nota(request):
    if request.method == "POST":
        # Captura os dados digitados no formulário HTML (via POST)
        v_nome = request.POST.get("nome")
        v_cidade = request.POST.get("cidade")
        v_estado = request.POST.get("estado", "MT")  # Padrão 'MT' se vazio
        v_curso = request.POST.get("curso")
        v_nota = request.POST.get("nota")
        v_ano = request.POST.get("ano", 2026)  # Padrão 2026 se vazio

        # Salva o novo registro diretamente na tabela Nota do banco de dados
        Nota.objects.create(
            nome=v_nome,
            cidade=v_cidade,
            estado=v_estado,
            curso=v_curso,
            nota=v_nota,
            ano=v_ano,
        )

        # Redireciona o usuário de volta para a página inicial após salvar
        return redirect("home")

    return render(request, "notas/escrever_nota.html")
