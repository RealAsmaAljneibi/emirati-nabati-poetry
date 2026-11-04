// Socratic questions shown in the side panel. Ships EMPTY: the expert writes them, not the model.
// TODO(expert): supply the questions, each as { ar, en }.
export interface SocraticQuestion {
  ar: string;
  en: string;
}

export const SOCRATIC_QUESTIONS: SocraticQuestion[] = [];
