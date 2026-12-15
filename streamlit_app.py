import streamlit as st
import streamlit.components.v1 as components
from datetime import date, datetime, time, timedelta
import urllib.parse
import re
import json
import os

st.set_page_config(page_title="Espaço FV | Espaço de Beleza", page_icon="✨", layout="centered", initial_sidebar_state="collapsed")

ARQUIVO_DADOS = "dados_espacofv.json"
NOMES_DIAS = list(("Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"))

def carregar_dados():
    grade_padrao = {}
    for d in range(7):
        grade_padrao[str(d)] = {
            "ativo": (d != 6),
            "inicio": "08:00",
            "fim": "18:00" if d != 5 else "17:00",
            "almoco_ini": "12:00",
            "almoco_fim": "13:30"
        }
    padrao = {
        "intervalo": 45,
        "grade_semanal": grade_padrao,
        "datas_off": list(),
        "servicos": list((
            {"nome": "Design simples", "preco": "R$ 30,00"},
            {"nome": "Design com henna", "preco": "R$ 45,00"},
            {"nome": "Limpeza de pele", "preco": "R$ 90,00"},
            {"nome": "Brow Lamination", "preco": "R$ 110,00"},
            {"nome": "Lash Lifting", "preco": "R$ 110,00"},
            {"nome": "Epilação buço", "preco": "R$ 15,00"},
        )),
        "agenda": list()
    }
    if os.path.exists(ARQUIVO_DADOS):
        try:
            with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
                salvo = json.load(f)
                padrao.update(salvo)
        except Exception:
            pass
    return padrao

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

dados = carregar_dados()

def str_para_time(hhmm: str) -> time:
    p = hhmm.split(":")
    return time(int(p[0]), int(p[1]))

def extrair_valor(texto_preco: str) -> float:
    limpo = re.sub(r"[^\d,\.]", "", str(texto_preco)).replace(".", "").replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return 0.0

def formatar_reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def limpar_telefone(tel: str) -> str:
    nums = re.sub(r"\D", "", str(tel))
    if len(nums) in (10, 11):
        return "55" + nums
    return nums

def montar_link_zap(numero: str, texto: str = "") -> str:
    b = chr(47)
    q = chr(63)
    url = "https:" + b + b + "wa.me" + b + numero
    if texto:
        url += q + "text=" + urllib.parse.quote(texto)
    return url

def config_do_dia(dt: date) -> dict:
    if dt.isoformat() in dados["datas_off"]:
        return {"ativo": False, "inicio": "08:00", "fim": "18:00", "almoco_ini": "12:00", "almoco_fim": "13:30"}
    return dados["grade_semanal"].get(str(dt.weekday()), {"ativo": False})

def dia_fechado(dt: date) -> bool:
    return not config_do_dia(dt).get("ativo", False)
st.markdown("""
<style>
  .stApp { background-color: #fdf6f6; color: #5c2322; }
  .brand-box {
      background-color: #f6c7c4;
      border-radius: 18px;
      text-align: center;
      padding: 18px 12px 20px;
      margin-bottom: 16px;
      box-shadow: 0 6px 18px rgba(133, 52, 51, 0.14);
      border: 1px solid #e5a9a5;
  }
  .banner-open { background: #ecfdf5; border: 1px solid #10b981; color: #065f46; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .banner-closed { background: #fef2f2; border: 1px solid #ef4444; color: #991b1b; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .social-links { display: flex; gap: 10px; justify-content: center; margin-bottom: 18px; }
  .social-btn { flex: 1; text-align: center; padding: 11px; border-radius: 10px; text-decoration: none; font-weight: 700; font-size: 0.85rem; background: #ffffff; box-shadow: 0 2px 6px rgba(0,0,0,0.05); }
  .insta-btn { border: 1px solid #853433; color: #853433 !important; }
  .zap-btn { border: 1px solid #16a34a; color: #15803d !important; }
  .metric-card { background: #ffffff; border: 1px solid #f0d4d2; border-radius: 12px; padding: 12px; text-align: center; margin-bottom: 10px; box-shadow: 0 2px 6px rgba(133,52,51,0.06); }
  .metric-title { font-size: 0.75rem; color: #7f4443; text-transform: uppercase; letter-spacing: 0.8px; font-weight: 700; }
  .metric-val { font-size: 1.35rem; font-weight: 800; color: #853433; margin-top: 4px; }
  .agenda-card { background: #ffffff; border-left: 5px solid #853433; border-radius: 10px; padding: 12px 14px; margin-bottom: 8px; box-shadow: 0 2px 6px rgba(133,52,51,0.06); }
  .total-box { background: #853433; color: #ffffff; border-radius: 10px; padding: 12px; text-align: center; font-weight: 800; font-size: 1.05rem; margin: 10px 0; }
  div.stButton > button { width: 100%; background: linear-gradient(135deg, #853433, #a14443); color: #ffffff; font-weight: 800; border: none; border-radius: 10px; padding: 0.65rem 1rem; }
</style>
<div class="brand-box">
  <svg width="240" height="175" viewBox="0 0 300 220">
    <!-- Círculo aberto superior e inferior no tom vinho #853433 -->
    <path d="M 52 96 A 98 98 0 0 1 248 96" fill="none" stroke="#853433" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M 56 134 A 98 98 0 0 0 244 134" fill="none" stroke="#853433" stroke-width="2.2" stroke-linecap="round"/>
    <!-- Texto superior ESPAÇO -->
    <text x="150" y="58" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="17" letter-spacing="4" fill="#853433">ESPAÇO</text>
    <!-- Monograma FV estilizado com arabesco -->
    <text x="150" y="138" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-style="italic" font-size="76" fill="#853433">Fv</text>
    <path d="M 18 118 C 36 135, 75 112, 114 114" fill="none" stroke="#853433" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 18 118 C 12 110, 22 102, 28 108" fill="none" stroke="#853433" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M 182 114 C 222 104, 260 112, 282 94" fill="none" stroke="#853433" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 282 94 C 288 86, 276 80, 271 87" fill="none" stroke="#853433" stroke-width="2.2" stroke-linecap="round"/>
    <!-- Texto inferior ESPAÇO DE BELEZA -->
    <text x="150" y="182" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="13" letter-spacing="3.5" fill="#853433">ESPAÇO DE BELEZA</text>
  </svg>
</div>
""", unsafe_allow_html=True)

hoje = date.today()
modo_admin = st.query_params.get("admin") == "1"
if modo_admin:
    st.subheader("Portal Administrativo — Espaço FV")
    if "logado" not in st.session_state:
        st.session_state.logado = False

    if not st.session_state.logado:
        usuario_in = st.text_input("Login:", placeholder="Digite seu login")
        senha_in = st.text_input("Senha:", type="password", placeholder="Digite sua senha")
        if st.button("Entrar no Painel"):
            if usuario_in.strip().lower() == "espacofv" and senha_in == "fv2026":
                st.session_state.logado = True
                st.rerun()
            else:
                st.error("Login ou senha incorretos.")
    else:
        col_top1, col_top2 = st.columns(list((3, 1)))
        col_top1.success("Bem-vinda ao Painel do Espaço FV!")
        if col_top2.button("Sair"):
            st.session_state.logado = False
            st.rerun()

        tab_agenda, tab_fin, tab_precos, tab_folgas = st.tabs(["Agenda do Mês", "Faturamento", "Serviços / Valores", "Dias e Horários"])

        with tab_agenda:
            st.markdown("#### Visão Completa dos Horários Marcados")
            ativos = list((a for a in dados["agenda"] if a.get("status") != "Cancelado"))
            qtd_hoje = len(list((a for a in ativos if a["data"] == hoje.isoformat())))
            qtd_mes = len(list((a for a in ativos if date.fromisoformat(a["data"]).year == hoje.year and date.fromisoformat(a["data"]).month == hoje.month)))
            qtd_pendentes = len(list((a for a in ativos if a.get("status") == "Agendado")))

            k1, k2, k3 = st.columns(3)
            k1.markdown(f'<div class="metric-card"><div class="metric-title">Hoje</div><div class="metric-val">{qtd_hoje}</div></div>', unsafe_allow_html=True)
            k2.markdown(f'<div class="metric-card"><div class="metric-title">No Mês</div><div class="metric-val">{qtd_mes}</div></div>', unsafe_allow_html=True)
            k3.markdown(f'<div class="metric-card"><div class="metric-title">A Confirmar</div><div class="metric-val">{qtd_pendentes}</div></div>', unsafe_allow_html=True)

            modo_visao = st.radio("Visualizar agendamentos:", list(("Todos do Mês Atual", "Todos Futuros", "Filtrar por Dia Específico")), horizontal=True)
            lista_filtrada = sorted(list((enumerate(dados["agenda"]))), key=lambda x: (x[1]["data"], x[1]["hora"]))

            if modo_visao == "Todos do Mês Atual":
                mes_sel = st.selectbox("Mês:", list(range(1, 13)), index=hoje.month - 1, format_func=lambda m: f"Mês {m:02d}/{hoje.year}")
                lista_filtrada = list(((idx, it) for idx, it in lista_filtrada if date.fromisoformat(it["data"]).year == hoje.year and date.fromisoformat(it["data"]).month == mes_sel))
            elif modo_visao == "Filtrar por Dia Específico":
                filtro_dia = st.date_input("Escolha o dia:", value=hoje, format="DD/MM/YYYY", key="filtro_ag")
                lista_filtrada = list(((idx, it) for idx, it in lista_filtrada if it["data"] == filtro_dia.isoformat()))

            if not lista_filtrada:
                st.info("Nenhum horário marcado encontrado para este período.")
            else:
                opcoes_extras = list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"]))
                for idx_real, item in lista_filtrada:
                    st_atual = item.get("status", "Agendado")
                    if st_atual == "Cancelado":
                        continue
                    val_formatado = formatar_reais(float(item.get("valor_num", 0.0)))
                    st.markdown(f'<div class="agenda-card"><strong>{item["data_br"]} às {item["hora"]}</strong> — {item["cliente"]}<br><span style="color:#5c2322; font-weight:600;">Serviços: {item["servico"]}</span><br><span style="color:#7f4443;">Total: <strong>{val_formatado}</strong> • WhatsApp: {item["telefone"] or "Não informado"}</span><br><span style="font-size:0.8rem; font-weight:700; color:#853433;">Status: {st_atual}</span></div>', unsafe_allow_html=True)

                    with st.expander(f"+ Adicionar procedimento extra na hora para {item['cliente']}"):
                        extra_sel = st.selectbox("Procedimento extra feito na hora:", opcoes_extras, key=f"ext_sel_{idx_real}")
                        if st.button("Somar Procedimento Extra", key=f"ext_btn_{idx_real}"):
                            pe = extra_sel.split(" — ")
                            nome_ext = pe[0]
                            val_ext = extrair_valor(pe[1] if len(pe) > 1 else "0")
                            dados["agenda"][idx_real]["servico"] += f" + {nome_ext}"
                            dados["agenda"][idx_real]["valor_num"] = float(item.get("valor_num", 0.0)) + val_ext
                            lista_itens = item.get("itens_lista", list(({"nome": item.get("nome_corte", item["servico"]), "valor": float(item.get("valor_num", 0.0))},)))
                            lista_itens.append({"nome": nome_ext, "valor": val_ext})
                            dados["agenda"][idx_real]["itens_lista"] = lista_itens
                            salvar_dados(dados)
                            st.success(f"{nome_ext} adicionado!")
                            st.rerun()

                    b1, b2, b3 = st.columns(3)
                    tel_limpo = limpar_telefone(item.get("telefone", ""))
                    if tel_limpo:
                        resp_txt = f"Olá {item['cliente']}! Aqui é do *Espaço FV – Espaço de Beleza*. Seu horário dia *{item['data_br']} às {item['hora']}* ({item['servico']}) está *CONFIRMADO*! Te aguardo."
                        url_resp = montar_link_zap(tel_limpo, resp_txt)
                        b1.link_button("Confirmar Zap", url_resp, use_container_width=True)
                    elif b1.button("Confirmar", key=f"cf_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Confirmado"
                        salvar_dados(dados)
                        st.rerun()
                    if b2.button("Marcar Pago", key=f"pg_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Pago"
                        salvar_dados(dados)
                        st.rerun()
                    if b3.button("Liberar Vaga", key=f"cn_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Cancelado"
                        salvar_dados(dados)
                        st.rerun()
        with tab_fin:
            inicio_semana = hoje - timedelta(days=hoje.weekday())
            ganho_dia = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and date.fromisoformat(i["data"]) == hoje)
            ganho_semana = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and inicio_semana <= date.fromisoformat(i["data"]) <= hoje)
            ganho_mes = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and date.fromisoformat(i["data"]).year == hoje.year and date.fromisoformat(i["data"]).month == hoje.month)
            m1, m2, m3 = st.columns(3)
            m1.markdown(f'<div class="metric-card"><div class="metric-title">Hoje</div><div class="metric-val">{formatar_reais(ganho_dia)}</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="metric-card"><div class="metric-title">Na Semana</div><div class="metric-val">{formatar_reais(ganho_semana)}</div></div>', unsafe_allow_html=True)
            m3.markdown(f'<div class="metric-card"><div class="metric-title">No Mês</div><div class="metric-val">{formatar_reais(ganho_mes)}</div></div>', unsafe_allow_html=True)

            ranking = {}
            for it in dados["agenda"]:
                if it.get("status") != "Cancelado" and date.fromisoformat(it["data"]).year == hoje.year and date.fromisoformat(it["data"]).month == hoje.month:
                    itens_det = it.get("itens_lista")
                    if itens_det:
                        for sub in itens_det:
                            ns = sub["nome"]
                            v_sub = float(sub["valor"])
                            ranking[ns] = {"qtd": ranking.get(ns, {"qtd": 0, "total": 0.0})["qtd"] + 1, "total": ranking.get(ns, {"qtd": 0, "total": 0.0})["total"] + v_sub}
                    else:
                        ns = it.get("nome_corte", it["servico"])
                        v_sub = float(it.get("valor_num", 0.0))
                        ranking[ns] = {"qtd": ranking.get(ns, {"qtd": 0, "total": 0.0})["qtd"] + 1, "total": ranking.get(ns, {"qtd": 0, "total": 0.0})["total"] + v_sub}

            st.markdown("#### Procedimentos Que Mais Geraram Ganho no Mês")
            if not ranking:
                st.info("Nenhum atendimento registrado neste mês ainda.")
            else:
                for pos, (sn, inf) in enumerate(sorted(ranking.items(), key=lambda x: x[1]["total"], reverse=True), start=1):
                    st.write(f"**{pos}º {sn}** — {inf['qtd']} atendimento(s) • Total: **{formatar_reais(inf['total'])}**")

            st.divider()
            av_srvs = st.multiselect("Registrar atendimento avulso (sem agendamento pelo link):", list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"])), key="av_srvs")
            if st.button("+ Registrar Ganho Agora") and av_srvs:
                nomes_av = list()
                itens_av = list()
                total_av = 0.0
                for item_str in av_srvs:
                    pa = item_str.split(" — ")
                    v_item = extrair_valor(pa[1] if len(pa) > 1 else "0")
                    nomes_av.append(pa[0])
                    itens_av.append({"nome": pa[0], "valor": v_item})
                    total_av += v_item
                dados["agenda"].append({"data": hoje.isoformat(), "data_br": hoje.strftime("%d/%m/%Y"), "hora": datetime.now().strftime("%H:%M"), "servico": " + ".join(nomes_av), "nome_corte": " + ".join(nomes_av), "itens_lista": itens_av, "valor_num": total_av, "cliente": "Cliente Balcão", "telefone": "", "status": "Pago"})
                salvar_dados(dados)
                st.rerun()
        with tab_precos:
            st.markdown("#### Editar Serviços e Valores (Atualiza no Portal do Cliente)")
            for idx, srv in enumerate(dados["servicos"]):
                cs1, cs2, cs3 = st.columns(list((3, 2, 1)))
                srv["nome"] = cs1.text_input("Serviço", value=srv["nome"], key=f"sn_{idx}", label_visibility="collapsed")
                srv["preco"] = cs2.text_input("Valor", value=srv["preco"], key=f"sp_{idx}", label_visibility="collapsed")
                if cs3.button("X", key=f"del_{idx}"):
                    dados["servicos"].pop(idx)
                    salvar_dados(dados)
                    st.rerun()
            if st.button("Salvar Tabela de Serviços"):
                salvar_dados(dados)
                st.success("Serviços e valores atualizados!")
            st.divider()
            novo_c = st.text_input("Adicionar novo procedimento:", placeholder="Ex: Hidratação Facial")
            novo_p = st.text_input("Valor:", placeholder="Ex: R$ 50,00")
            if st.button("+ Adicionar Novo Serviço"):
                if novo_c.strip():
                    dados["servicos"].append({"nome": novo_c.strip(), "preco": novo_p.strip() or "R$ 0,00"})
                    salvar_dados(dados)
                    st.rerun()

        with tab_folgas:
            st.markdown("#### Horários de Atendimento por Dia da Semana")
            opcoes_int = list((30, 40, 45, 60))
            dados["intervalo"] = st.selectbox("Duração média de cada horário (minutos):", opcoes_int, index=opcoes_int.index(dados["intervalo"]))

            for d_idx in range(7):
                d_key = str(d_idx)
                cfg_d = dados["grade_semanal"][d_key]
                with st.expander(f"{NOMES_DIAS[d_idx]} — {'ABERTO (' + cfg_d['inicio'] + ' às ' + cfg_d['fim'] + ')' if cfg_d['ativo'] else 'FECHADO'}"):
                    cfg_d["ativo"] = st.checkbox("Atende neste dia", value=cfg_d["ativo"], key=f"at_{d_idx}")
                    if cfg_d["ativo"]:
                        c1, c2 = st.columns(2)
                        t1 = c1.time_input("Abertura:", value=str_para_time(cfg_d["inicio"]), key=f"ini_{d_idx}")
                        t2 = c1.time_input("Início Almoço:", value=str_para_time(cfg_d["almoco_ini"]), key=f"aini_{d_idx}")
                        t3 = c2.time_input("Fechamento:", value=str_para_time(cfg_d["fim"]), key=f"fim_{d_idx}")
                        t4 = c2.time_input("Fim Almoço:", value=str_para_time(cfg_d["almoco_fim"]), key=f"afim_{d_idx}")
                        cfg_d["inicio"], cfg_d["almoco_ini"], cfg_d["fim"], cfg_d["almoco_fim"] = t1.strftime("%H:%M"), t2.strftime("%H:%M"), t3.strftime("%H:%M"), t4.strftime("%H:%M")

            if st.button("Salvar Grade de Horários"):
                salvar_dados(dados)
                st.success("Grade semanal atualizada!")

            st.divider()
            st.markdown("#### Bloquear Data Específica (Folga / Feriado)")
            nova_folga = st.date_input("Escolha a data que estará fechado:", value=hoje, format="DD/MM/YYYY", key="folga_dt")
            if st.button("Bloquear Esta Data") and nova_folga.isoformat() not in dados["datas_off"]:
                dados["datas_off"].append(nova_folga.isoformat())
                salvar_dados(dados)
                st.rerun()
            if dados["datas_off"]:
                st.write("Datas bloqueadas:", ", ".join(list((date.fromisoformat(d).strftime("%d/%m/%Y") for d in dados["datas_off"]))))
                if st.button("Limpar Datas Bloqueadas"):
                    dados["datas_off"] = list()
                    salvar_dados(dados)
                    st.rerun()
else:
    cfg_hoje = config_do_dia(hoje)
    if not cfg_hoje.get("ativo", False):
        st.markdown('<div class="banner-closed"><strong>ESPAÇO FECHADO HOJE</strong><br>Hoje não há atendimento. Confira abaixo nossos horários e agende para outro dia.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner-open">ATENDIMENTO NORMAL HOJE ({cfg_hoje["inicio"]} às {cfg_hoje["fim"]})<br>Intervalo: {cfg_hoje["almoco_ini"]} às {cfg_hoje["almoco_fim"]}</div>', unsafe_allow_html=True)

    num_dona = "55" + "84" + "988800641"
    url_zap_topo = montar_link_zap(num_dona)
    url_insta_topo = "https:" + chr(47) + chr(47) + "https://instagram.com" + chr(47) + "_espacofv" + chr(47)
    st.markdown(f'<div class="social-links"><a class="social-btn insta-btn" href="{url_insta_topo}" target="_blank">@_espacofv</a><a class="social-btn zap-btn" href="{url_zap_topo}" target="_blank">WhatsApp (84) 98880-0641</a></div>', unsafe_allow_html=True)

    with st.expander("Ver Dias e Horários de Atendimento da Semana"):
        for d_idx in range(7):
            cd = dados["grade_semanal"][str(d_idx)]
            if cd["ativo"]:
                st.write(f"**{NOMES_DIAS[d_idx]}:** {cd['inicio']} às {cd['fim']} *(Intervalo: {cd['almoco_ini']} às {cd['almoco_fim']})*")
            else:
                st.write(f"**{NOMES_DIAS[d_idx]}:** Fechado")

    st.subheader("1. Escolha os Procedimentos (pode marcar vários)")
    opcoes_servicos = list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"]))
    servicos_escolhidos = st.multiselect("Selecione um ou mais serviços:", opcoes_servicos, default=list((opcoes_servicos[0],)) if opcoes_servicos else list())

    total_cliente = 0.0
    nomes_selecionados = list()
    itens_selecionados = list()
    for item_str in servicos_escolhidos:
        ps = item_str.split(" — ")
        v_unit = extrair_valor(ps[1] if len(ps) > 1 else "0")
        nomes_selecionados.append(ps[0])
        itens_selecionados.append({"nome": ps[0], "valor": v_unit})
        total_cliente += v_unit

    if servicos_escolhidos:
        st.markdown(f'<div class="total-box">Valor Total: {formatar_reais(total_cliente)}</div>', unsafe_allow_html=True)

    st.subheader("2. Escolha o Dia e Horário")
    data_escolhida = st.date_input("Data do atendimento:", value=hoje, min_value=hoje, format="DD/MM/YYYY")
    cfg_data = config_do_dia(data_escolhida)

    if not cfg_data.get("ativo", False):
        st.error("Espaço fechado nesta data! Não há atendimento neste dia. Escolha outra data acima.")
    else:
        horarios_livres = list()
        atual = datetime.combine(data_escolhida, str_para_time(cfg_data["inicio"]))
        fim_dt = datetime.combine(data_escolhida, str_para_time(cfg_data["fim"]))
        alm_ini = datetime.combine(data_escolhida, str_para_time(cfg_data["almoco_ini"]))
        alm_fim = datetime.combine(data_escolhida, str_para_time(cfg_data["almoco_fim"]))
        ocupados = list((a["hora"] for a in dados["agenda"] if a["data"] == data_escolhida.isoformat() and a.get("status") != "Cancelado"))

        while atual < fim_dt:
            if not (alm_ini <= atual < alm_fim) and atual.strftime("%H:%M") not in ocupados:
                horarios_livres.append(atual.strftime("%H:%M"))
            atual += timedelta(minutes=dados["intervalo"])

        if not horarios_livres:
            st.warning("Todos os horários desta data já foram preenchidos. Escolha outro dia.")
        else:
            horario_escolhido = st.selectbox("Horários disponíveis:", horarios_livres)
            st.subheader("3. Seus Dados e Confirmação")
            nome_cliente = st.text_input("Seu Nome Completo:", placeholder="Ex: Maria Clara")
            tel_cliente = st.text_input("Seu WhatsApp (com DDD):", placeholder="Ex: 84 99999-9999")

            if st.button("Confirmar Agendamento"):
                if not servicos_escolhidos:
                    st.warning("Selecione pelo menos um procedimento acima.")
                elif not nome_cliente.strip():
                    st.warning("Por favor, digite seu nome para confirmar.")
                else:
                    dados_atuais = carregar_dados()
                    if any(a["data"] == data_escolhida.isoformat() and a["hora"] == horario_escolhido and a.get("status") != "Cancelado" for a in dados_atuais["agenda"]):
                        st.error("Esse horário acabou de ser reservado! Escolha outro acima.")
                    else:
                        resumo_servicos = " + ".join(nomes_selecionados)
                        dados_atuais["agenda"].append({
                            "data": data_escolhida.isoformat(),
                            "data_br": data_escolhida.strftime("%d/%m/%Y"),
                            "hora": horario_escolhido,
                            "servico": resumo_servicos,
                            "nome_corte": resumo_servicos,
                            "itens_lista": itens_selecionados,
                            "valor_num": total_cliente,
                            "cliente": nome_cliente.strip(),
                            "telefone": tel_cliente.strip(),
                            "status": "Agendado"
                        })
                        salvar_dados(dados_atuais)
                        msg = (
                            f"Olá *Espaço FV – Espaço de Beleza*! Gostaria de confirmar meu agendamento:\n\n"
                            f"*Cliente:* {nome_cliente.strip()}\n"
                            f"*Serviços:* {resumo_servicos}\n"
                            f"*Valor Total:* {formatar_reais(total_cliente)}\n"
                            f"*Data:* {data_escolhida.strftime('%d/%m/%Y')}\n"
                            f"*Horário:* {horario_escolhido}"
                        )
                        if tel_cliente.strip():
                            msg += f"\n*WhatsApp:* {tel_cliente.strip()}"
                        link_zap = montar_link_zap(num_dona, msg)
                        st.success(f"Horário {horario_escolhido} reservado! Abrindo WhatsApp...")
                        components.html(f'<script>window.open("{link_zap}", "_blank");</script>', height=0)
                        st.link_button("Abrir WhatsApp (84) 98880-0641", link_zap, use_container_width=True)
