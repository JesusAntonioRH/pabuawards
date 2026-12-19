export const BALLOT_KEY = "pabu-ballot-2026";

export type BallotChoice = {
  id: string;
  title: string;
};

export type Ballot = Record<string, BallotChoice>;

export function readBallot(): Ballot {
  try {
    const raw = localStorage.getItem(BALLOT_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw) as Ballot;
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch {
    return {};
  }
}

export function writeChoice(slug: string, choice: BallotChoice) {
  const ballot = readBallot();
  ballot[slug] = choice;
  localStorage.setItem(BALLOT_KEY, JSON.stringify(ballot));
}
