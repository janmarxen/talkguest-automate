# TalkGuest - Análise de Ocupação e Faturação

## Como Usar (3 Passos Simples)

### Passo 1: Configuração Inicial (Fazer Uma Vez)
1. Duplo clique em `SETUP.bat`
2. Aguardar conclusão.
3. Veras "Setup Complete!"

### Passo 2: Preparar os Ficheiros
1. Colocar os ficheiros Excel das reservas e hospedes na pasta `data`
2. Abrir `config.yml` com o Notepad
3. Alterar os nomes dos ficheiros para corresponder aos que meteste em `data`:
   ```
   guests_file: "data/FICHEIRO_HOSPEDES.xlsx"
   reservations_file: "data/FICHEIRO_RESERVAS.xlsx"
   ```
4. Guardar e fechar

### Passo 3: Processar os Dados
1. Duplo clique em `RUN.bat`
2. Aguardar processamento
3. Encontrar resultados na pasta `output`!

## Relatórios Gerados

### Relatório de Ocupação
**Primeira necessidade:** Análise de ocupação detalhada
- **Agrupado por propriedade, depois por nacionalidade**
- **Número de hóspedes por nacionalidade (dentro de cada propriedade)**
- **Total de noites por nacionalidade (dentro de cada propriedade)** 
- **Hóspedes × noites por nacionalidade (dentro de cada propriedade)**
- **Ocupação por propriedade agrupada:**
  - Angra I, II e III (juntas)
  - Doze Ribeiras 0 e 1 (juntas)
  - Casa 1 até Casa 5 (separadas)

### Relatório de Faturação 
**Segunda necessidade:** Análise financeira por casa
- **Valor bruto por casa** (todas as casas separadamente)
- **Valor líquido = Valor total - Comissão - IVA**
  - 4% IVA para propriedades dos Açores
  - 6% IVA para propriedades da Fuzeta
- **Cálculos detalhados** de todas as deduções
- **Resumo financeiro geral**

## Agrupamento de Propriedades

A ferramenta agrupa automaticamente as propriedades conforme solicitado:
- **Angra I + Angra II + Angra III** = "Angra (I, II, III combinado)"
- **Doze Ribeiras 0 + Doze Ribeiras 1** = "Doze Ribeiras (0, 1 combinado)"
- **Casa 1, Casa 2, Casa 3, Casa 4, Casa 5** = Mantidas separadas
- **Fuzeta 0 + Fuzeta 1** = Para ocupação combinadas, para faturação separadas

## Resolução de Problemas

### "Erro de ficheiro não encontrado"
- Verificar se ficheiros Excel estão na pasta `data`
- Confirmar nomes em `config.yml` correspondem exatamente aos ficheiros
- Usar formato `.xlsx` (não `.xls`)

### "Erro de Python"
- Executar `SETUP.bat` novamente
- Verificar ligação à Internet durante setup

### "Sem resultados"
- Verificar se nomes de hóspedes coincidem entre ficheiros
- Consultar `error.log` para detalhes

## Lista de Verificação

Antes de processar:
- [ ] Ficheiros Excel na pasta `data`
- [ ] Nomes em `config.yml` corretos
- [ ] Ficheiros em formato `.xlsx`
- [ ] Excel fechado (se ficheiros estiverem abertos)

Após processamento:
- [ ] Ficheiros criados na pasta `output`
- [ ] Relatório de ocupação com estatísticas
- [ ] Relatório de faturação com valores líquidos
- [ ] Sem erros no `error.log`

---
