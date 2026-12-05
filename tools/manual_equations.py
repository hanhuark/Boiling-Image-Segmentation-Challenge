"""Equation source for native Word math and GitHub-rendered documentation."""

from manual_math import cardinality as card, delimit as par, fraction as frac
from manual_math import root, run, seq, sub, subsup, summation as sigma, sup


def equations():
    pi, gi = sub("P", "i"), sub("G", "i")
    tp, fp, fn = [sub(run(name, True), "i") for name in ["TP", "FP", "FN"]]
    bp, bg = sub("B", "P"), sub("B", "G")
    precision, recall = sub("p", "B"), sub("r", "B")
    alpha_p, alpha_g = subsup("α", "A,i", "P"), subsup("α", "A,i", "G")
    eq = {}
    eq["valid_sem"] = (r"V_{S,i}=R_i\cap U_i^{\mathrm c}", seq(sub("V", "S,i"), "=", sub("R", "i"), "∩", subsup("U", "i", run("c", True))))
    eq["tolerance"] = (r"\delta_i=\max\{1,\lceil0.005\sqrt{w_i^2+h_i^2}\rceil\}", seq(sub("δ", "i"), "=", run("max", True), par(seq("1,", par(seq("0.005", root(seq(subsup("w", "i", "2"), "+", subsup("h", "i", "2")))), "⌈", "⌉")), "{", "}")))
    eq["valid_inst"] = (r"V_{I,i}=R_i\cap[\operatorname{dilate}_{\delta_i}(U_i\cup C_i)]^{\mathrm c}", seq(sub("V", "I,i"), "=", sub("R", "i"), "∩", sup(par(seq(sub(run("dilate", True), sub("δ", "i")), par(seq(sub("U", "i"), "∪", sub("C", "i")))), "[", "]"), run("c", True))))
    eq["pixel_counts"] = (r"TP_i=|P_i\cap G_i|,\quad FP_i=|P_i\cap G_i^{\mathrm c}|,\quad FN_i=|G_i\cap P_i^{\mathrm c}|", seq(tp, "=", card(seq(pi, "∩", gi)), ",  ", fp, "=", card(seq(pi, "∩", subsup("G", "i", run("c", True)))), ",  ", fn, "=", card(seq(gi, "∩", subsup("P", "i", run("c", True))))))
    eq["iou"] = (r"J_i=\frac{|P_i\cap G_i|}{|P_i\cup G_i|}=\frac{TP_i}{TP_i+FP_i+FN_i}", seq(sub("J", "i"), "=", frac(card(seq(pi, "∩", gi)), card(seq(pi, "∪", gi))), "=", frac(tp, seq(tp, "+", fp, "+", fn))))
    eq["dice"] = (r"D_i=\frac{2TP_i}{2TP_i+FP_i+FN_i}=\frac{2J_i}{1+J_i}", seq(sub("D", "i"), "=", frac(seq("2", tp), seq("2", tp, "+", fp, "+", fn)), "=", frac(seq("2", sub("J", "i")), seq("1+", sub("J", "i")))))
    eq["contour"] = (r"B(M)=M\cap[\operatorname{erode}_{4}(M)]^{\mathrm c}", seq("B", par("M"), "=M∩", sup(par(seq(sub(run("erode", True), "4"), par("M")), "[", "]"), run("c", True))))
    eq["support"] = (r"K_i=\{x\in V_{S,i}:d(x,\partial R_i)>\delta_i,\ d(x,U_i)>\delta_i\}", seq(sub("K", "i"), "=", par(seq("x∈", sub("V", "S,i"), ": d", par(seq("x,∂", sub("R", "i"))), ">", sub("δ", "i"), ", d", par(seq("x,", sub("U", "i"))), ">", sub("δ", "i")), "{", "}")))
    eq["boundaries"] = (r"B_P=B(M_i^P)\cap K_i,\qquad B_G=B(M_i^G)\cap K_i", seq(bp, "=B", par(subsup("M", "i", "P")), "∩", sub("K", "i"), ",  ", bg, "=B", par(subsup("M", "i", "G")), "∩", sub("K", "i")))
    eq["boundary_precision"] = (r"p_B=\frac{\sum_{x\in B_P}{\bf1}[d(x,B_G)\le\delta_i]}{|B_P|}", seq(precision, "=", frac(sigma(seq("x∈", bp), None, seq("1", par(seq("d", par(seq("x,", bg)), "≤", sub("δ", "i")), "[", "]"))), card(bp))))
    eq["boundary_recall"] = (r"r_B=\frac{\sum_{y\in B_G}{\bf1}[d(y,B_P)\le\delta_i]}{|B_G|}", seq(recall, "=", frac(sigma(seq("y∈", bg), None, seq("1", par(seq("d", par(seq("y,", bp)), "≤", sub("δ", "i")), "[", "]"))), card(bg))))
    eq["semantic_score"] = (r"F_{B,i}=\frac{2p_Br_B}{p_B+r_B},\qquad s_{S,i}=\frac{J_i+F_{B,i}}{2}", seq(sub("F", "B,i"), "=", frac(seq("2", precision, recall), seq(precision, "+", recall)), ",  ", sub("s", "S,i"), "=", frac(seq(sub("J", "i"), "+", sub("F", "B,i")), "2")))
    eq["area"] = (r"\alpha_{A,i}^{P}=\frac{|P_i|}{|V_{S,i}|},\qquad\alpha_{A,i}^{G}=\frac{|G_i|}{|V_{S,i}|}", seq(alpha_p, "=", frac(card(pi), card(sub("V", "S,i"))), ",  ", alpha_g, "=", frac(card(gi), card(sub("V", "S,i")))))
    eq["error"] = (r"e_{\alpha,i}=\alpha_{A,i}^{P}-\alpha_{A,i}^{G}", seq(sub("e", "α,i"), "=", alpha_p, "−", alpha_g))
    eq["weights"] = (r"w_d=\frac1{2F_bD_{bf}},\qquad\sum_{d\in\mathcal D}w_d=1", seq(sub("w", "d"), "=", frac("1", seq("2", sub("F", "b"), sub("D", "bf"))), ",  ", sigma("d∈D", None, sub("w", "d")), "=1"))
    eq["hierarchy"] = (r"\mathcal M(x)=\sum_{d\in\mathcal D}w_d\frac1{G_d}\sum_{g=1}^{G_d}\frac1{n_{dg}}\sum_{i=1}^{n_{dg}}x_{dgi}", seq("M", par("x"), "=", sigma("d∈D", None, seq(sub("w", "d"), frac("1", sub("G", "d")), sigma("g=1", sub("G", "d"), seq(frac("1", sub("n", "dg")), sigma("i=1", sub("n", "dg"), sub("x", "dgi"))))))))
    eq["semantic_aggregate"] = (r"A_S=\mathcal M(s_S),\quad\mathrm{MAE}_\alpha=\mathcal M(|e_\alpha|),\quad\mathrm{Bias}_\alpha=\mathcal M(e_\alpha)", seq(sub("A", "S"), "=M", par(sub("s", "S")), ",  ", sub(run("MAE", True), "α"), "=M", par(card(sub("e", "α"))), ",  ", sub(run("Bias", True), "α"), "=M", par(sub("e", "α"))))
    eq["instance_iou"] = (r"\operatorname{IoU}_{jk}=\frac{|P'_j\cap G'_k|}{|P'_j\cup G'_k|}", seq(sub(run("IoU", True), "jk"), "=", frac(card(seq(subsup("P", "j", "′"), "∩", subsup("G", "k", "′"))), card(seq(subsup("P", "j", "′"), "∪", subsup("G", "k", "′"))))))
    eq["pr"] = (r"p_k=\frac{TP_k}{TP_k+FP_k},\qquad r_k=\frac{TP_k}{N_G}", seq(sub("p", "k"), "=", frac(sub(run("TP", True), "k"), seq(sub(run("TP", True), "k"), "+", sub(run("FP", True), "k"))), ",  ", sub("r", "k"), "=", frac(sub(run("TP", True), "k"), sub("N", "G"))))
    eq["interpolated"] = (r"p^*_{d,\tau}(r)=\max\big(\{p_k:r_k\ge r\}\cup\{0\}\big)", seq(subsup("p", "d,τ", "*"), par("r"), "=", run("max", True), par(seq(par(seq(sub("p", "k"), ":", sub("r", "k"), "≥r"), "{", "}"), "∪{0}"))))
    eq["ap_tau"] = (r"AP_{d,\tau}=\frac1{101}\sum_{q=0}^{100}p^*_{d,\tau}(q/100)", seq(sub(run("AP", True), "d,τ"), "=", frac("1", "101"), sigma("q=0", "100", seq(subsup("p", "d,τ", "*"), par(frac("q", "100"))))))
    eq["ap_domain"] = (r"AP_d=\frac1{10}\sum_{\tau\in\{0.50,0.55,\ldots,0.95\}}AP_{d,\tau},\qquad A_I=\sum_{d\in\mathcal D}w_dAP_d", seq(sub(run("AP", True), "d"), "=", frac("1", "10"), sigma("τ∈T", None, sub(run("AP", True), "d,τ")), ",  ", sub("A", "I"), "=", sigma("d∈D", None, seq(sub("w", "d"), sub(run("AP", True), "d")))))
    eq["count_error"] = (r"e_{n,i}=n_i^P-n_i^G,\quad\mathrm{MAE}_n=\mathcal M(|e_n|),\quad\mathrm{Bias}_n=\mathcal M(e_n)", seq(sub("e", "n,i"), "=", subsup("n", "i", "P"), "−", subsup("n", "i", "G"), ",  ", sub(run("MAE", True), "n"), "=M", par(card(sub("e", "n"))), ",  ", sub(run("Bias", True), "n"), "=M", par(sub("e", "n"))))
    eq["diameter"] = (r"d_{\rm eq}=2\sqrt{a/\pi},\qquad\operatorname{coverage}_{0.50}=N_{\rm matched}/N_G", seq(sub("d", run("eq", True)), "=2", root(frac("a", "π")), ",  ", sub(run("coverage", True), "0.50"), "=", frac(sub("N", run("matched", True)), sub("N", "G"))))
    eq["size_mae"] = (r"\mathrm{MAE}_{\rm size,d}=\frac1{|L_d|}\sum_{(j,k)\in L_d}|d_{{\rm eq},j}^P-d_{{\rm eq},k}^G|", seq(sub(run("MAE", True), "size,d"), "=", frac("1", card(sub("L", "d"))), sigma(seq("(j,k)∈", sub("L", "d")), None, card(seq(subsup("d", "eq,j", "P"), "−", subsup("d", "eq,k", "G"))))))
    eq["technical_percent"] = (r"S_{t,\rm technical}=100A_t,\qquad t\in\{S,I\}", seq(sub("S", "t,technical"), "=100", sub("A", "t"), ",  t∈{S,I}"))
    eq["integration"] = (r"S_{t,\rm final}=80A_t+R_t,\qquad0\le R_t\le20", seq(sub("S", "t,final"), "=80", sub("A", "t"), "+", sub("R", "t"), ",  0≤", sub("R", "t"), "≤20"))
    eq["runtime"] = (r"T_{\max}(N)=(300+5N)\,\mathrm{s}", seq(sub("T", "max"), par("N"), "=", par("300+5N"), " ", run("s", True)))
    return eq
