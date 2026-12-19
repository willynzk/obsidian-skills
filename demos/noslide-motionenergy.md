# noslide_motionenergy_nzk — demo

**Sua IA fez um slide. A gente mede e reprova.**

Vídeo com imagem parada e zoom lento parece vídeo, mas é slide.
Esta skill mede o movimento do render real e reprova antes de postar.

![antes e depois](../assets/demo-noslide.png)

| Métrica | Antes | Depois | Limite |
|---|---:|---:|---:|
| Motion energy | 4,44 | **10,75** | ≥ 7,0 |
| Frames parados | 24% | **9%** | ≤ 20% |
| Maior trecho parado | 9,25s | **2,00s** | ≤ 4,0s |

Método: análise de diferença entre frames do arquivo final,
janela a janela. Número vem do render, não da promessa.

Faz parte do pacote Vídeo / Motion e do Completo.
Vitrine pública: a skill completa fica no pacote.
