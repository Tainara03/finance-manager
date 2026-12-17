const labels: Record<string, string> = {
  receita: "Receita", despesa: "Despesa", cofrinho: "Cofrinho",
  investimento: "Investimento", estorno: "Estorno/Reembolso"
};

export function movementLabel(kind: string): string {
  return labels[kind] ?? kind;
}
