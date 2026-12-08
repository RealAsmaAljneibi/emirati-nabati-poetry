import type {
  EngineResponse,
  RetrieveMethod,
  NormaliseResult,
  ExampleResult,
  FeedbackResult,
  PoemResult,
  PronounceResult,
  RetrieveResult,
  RhymeResult,
  RhythmResult,
  SegmentResult,
} from "./types";

/** The UI never computes rhythm or rhyme itself; all analysis comes through this interface. */
export interface EngineAdapter {
  segment(text: string): Promise<EngineResponse<SegmentResult>>;
  rhythm(text: string, mode: string): Promise<EngineResponse<RhythmResult>>;
  rhyme(text: string): Promise<EngineResponse<RhymeResult>>;
  normalise(text: string): Promise<EngineResponse<NormaliseResult>>;
  pronounce(text: string): Promise<EngineResponse<PronounceResult>>;
  retrieve(query: string, method: RetrieveMethod): Promise<EngineResponse<RetrieveResult>>;
  poem(id: string): Promise<EngineResponse<PoemResult>>;
  /** Saves a user-confirmed reading for the next training run; never changes a dataset. */
  feedback(original: string, model: string, edited: string): Promise<EngineResponse<FeedbackResult>>;
  example(): Promise<EngineResponse<ExampleResult>>;
}
