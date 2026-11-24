// Content data for the WPH11 solved-papers audit report (2022 + 2021 sessions).
// Markup convention: "{^...}" renders the enclosed text as superscript (e.g. "10{^4} J").
module.exports = {

  execSummary: [
    "This report records a line by line check of the five published solved papers for the 2022 and 2021 sessions against their official Pearson mark schemes for WPH11/01. The check applies the agreed answer methodology, under which answer text is built from mark scheme sentences joined with connecting words such as because, so and and, with self-written explanation kept to a minimum. Every marked part of Section B was compared with its marking points, every multiple choice letter was compared with the mark scheme answer grid, and every light blue examiner note was traced back to the mark scheme. No changes were made to any paper, the audit is read only.",
    "The headline result is positive. Of the 120 marked parts across the five papers, 107 answers are already composed of mark scheme sentences in the required style, 5 mix mark scheme wording with self-written bridging text, 1 carries a final value on the answer line that differs from the mark scheme, and 7 include drawn arrows or curves that text extraction cannot verify and that need a short visual pass. All 50 multiple choice letters match the mark scheme answer grid. The punctuation rules introduced earlier hold everywhere, the mechanical scan found no em dashes, colons or semicolons in any answer layer of any paper.",
    "The defects that actually matter are few and specific. The January 2021 paper carries the only wrong side note (question 7, where the note claims the bearing is outside the oil at W, while the mark scheme treats W as inside the oil but below terminal velocity) and one examiner note with a wrong value (3.3 m where the same method gives about 3.6 m). The June 2022 paper has one placement defect, the answers to 18(b) and 18(c) are written in each other's printed answer spaces. October 2022 shows 1.9 \u00d7 10{^4} J on the 19(b)(i) answer line where the mark scheme reads 2.0 \u00d7 10{^4} J. January 2022 contains one clause about a rocket in a question that has no rocket.",
    "The recommended response is a touch-up pass, not a rewrite. The consolidated fix list in section 9 groups about 30 items into four priority bands, from content errors that could mislead a student down to optional visual checks of drawn elements. Each item is a small edit in the generator script of the paper concerned, followed by the usual generate, lint, render and publish checks."
  ],

  method: [
    "Five solved papers were audited, covering every 2022 and 2021 session published so far, October 2022 (WPH11/01 2210), June 2022 (2206), January 2022 (2201), June 2021 (2106) and January 2021 (2101). The published solved PDFs were used as the ground truth rather than the generator scripts, so the audit measures exactly what a reader of the site sees. The corresponding official mark scheme PDFs for the same sessions were used as the reference text.",
    "For each paper the answer ink layer was extracted span by span with its position, colour and font size, and the printed question paper layer was extracted in the same pass, which keeps question numbers, parts and mark totals attached to the right answers. For every marked part the marking points were quoted from the mark scheme and matched against the ink answer. For the ten multiple choice questions the chosen letter was compared with the mark scheme answer grid. The light blue examiner notes were checked against the alternatives and notes that the mark scheme actually lists. A mechanical scan checked the banned punctuation set across all ink spans. Section B totals were reconciled from the printed papers (70 marks in every session) so that no part was missed.",
    "The verdict categories used throughout this report are defined in the appendix. The only systematic limitation concerns drawn content, arrows, graph curves, shading and gradient triangles are vector strokes that no text extraction can see, so seven parts are marked DRAW and need a quick visual check of the rendered page rather than a text edit. Quotations in the findings are lightly condensed for space."
  ],

  overview: {
    intro: "Table 1 shows the verdict counts per paper and table 2 collects the findings that sit outside the main verdicts. The picture is consistent across all five sessions, the calculation parts reproduce the mark scheme equation, substitution and final value, and the explanation parts are largely mark scheme sentences joined with so, because and hence.",
    table1Caption: "Table 1  Verdict counts by paper (Section B parts carrying marks)",
    table1Header: ["Paper", "Code", "MCQ", "Parts", "Verbatim OK", "Partial", "Wrong value", "Draw"],
    table1Rows: [
      ["October 2022", "2210", "10 / 10", "24", "20", "2", "1", "1"],
      ["June 2022", "2206", "10 / 10", "25", "22", "0", "0", "3"],
      ["January 2022", "2201", "10 / 10", "24", "21", "2", "0", "1"],
      ["June 2021", "2106", "10 / 10", "25", "24", "1", "0", "0"],
      ["January 2021", "2101", "10 / 10", "22", "20", "0", "0", "2"],
      ["Total", "", "50 / 50", "120", "107", "5", "1", "7"]
    ],
    table2Caption: "Table 2  Findings outside the main verdicts",
    table2Header: ["Paper", "Ungrounded examiner notes", "Box rounding", "Placement", "MCQ side notes"],
    table2Rows: [
      ["October 2022", "0", "0", "0", "1 imprecise note (Q4)"],
      ["June 2022", "0", "0", "1 (Q18 b/c swap)", "0"],
      ["January 2022", "2 (Q12b, Q13b ii)", "0", "0", "0"],
      ["June 2021", "2 (Q11b, Q18c iii)", "3 (Q13b ii, Q14b, Q17b iii)", "0", "0"],
      ["January 2021", "5 (Q12b, Q13b, Q15, Q16b ii, Q18a)", "0", "0", "1 wrong note (Q7)"],
      ["Total", "9", "3", "1", "2"]
    ],
    commentary: [
      "Two failure modes account for almost everything the audit found. The first is small amounts of self-written connective text in explanation parts, a clause or sentence grafted onto otherwise verbatim mark scheme content, which drops a part below the 90 percent verbatim bar without changing the physics. The second is examiner notes in the light blue alternative style that quote acceptance ranges or routes the mark scheme never states, nine such rows exist across three of the papers. Neither failure mode changes the marks a student would earn, but both are exactly what the answer methodology asks to remove, and January 2021 shows the largest share.",
      "The five findings that go beyond wording are listed in the executive summary and called out again in the per paper sections. None of them repeats within a paper, and none affects more than one answer line, except the June 2022 placement swap which affects two blocks whose physics is itself correct."
    ]
  },

  papers: [
    {
      heading: "4. October 2022 Findings (WPH11/01 2210)",
      intro: "The October 2022 paper is close to the standard. All ten multiple choice letters match the mark scheme, all sixteen light blue examiner notes trace to mark scheme alternatives or notes, and every calculation reproduces the mark scheme working. Five items remain.",
      caption: "Table 3  October 2022 items",
      header: ["Part", "Marks", "Verdict", "Finding"],
      rows: [
        ["Q4", "1", "Imprecise note",
         "The side note says the velocity rises and then falls at a steady rate, which implies constant acceleration, the feature of rejected option D. The chosen letter A is correct, but option A has a continuously changing gradient. Reword the note to the mark scheme reason."],
        ["Q17(b)", "4", "Partial",
         "All four mark scheme points are present nearly verbatim, but the bridge sentence 'at terminal velocity W = U + D, so the forces balance at a lower speed, where D reaches the value W \u2212 U sooner' is self-written. The mark scheme needs only 'terminal velocity reduces (with increasing depth)'. Trim the bridge onto the mark scheme wording."],
        ["Q18(b)", "5", "Partial",
         "The five mark scheme points are covered, but the closing sentence 'the third law partner of the weight is the gravitational pull of the engine on the Earth' appears nowhere in the mark scheme. Delete it or replace it with mark scheme wording."],
        ["Q19(b)(i)", "4", "Wrong value",
         "The working matches the mark scheme example exactly and reaches 1.88 \u00d7 10{^4} J, but the printed answer line reads 1.9 \u00d7 10{^4} J while the mark scheme answer reads 2.0 \u00d7 10{^4} J. Align the answer line with the mark scheme value."],
        ["Q18(a)", "4", "Draw",
         "The three force labels carry the correct mark scheme magnitudes (1.2 \u00d7 10{^5} N from the truck, 3.0 \u00d7 10{^4} N air resistance, 1.5 \u00d7 10{^5} N from the rails). Arrow directions and the equal total length condition are drawn strokes and need a visual check."]
      ]
    },
    {
      heading: "5. June 2022 Findings (WPH11/01 2206)",
      intro: "The June 2022 paper has the cleanest wording of the five. All ten letters match, 22 of 25 parts are fully verbatim, all four examiner notes are grounded in the mark scheme, and the starred question 15 covers all six indicative content points in order. It also contains the only structural defect found in the audit.",
      caption: "Table 4  June 2022 items",
      header: ["Part", "Marks", "Verdict", "Finding"],
      rows: [
        ["Q18(b) and Q18(c)", "3 + 3", "Placement swap",
         "The two ink blocks are written in each other's printed answer spaces. The 18(b) working (s = u t + \u00bd a t{^2}, the quadratic, t = 6.62 s) sits in the 18(c) space on page 23, and the 18(c) working (ux = 39.2 m s{^-1} horizontally, the 245 m to 255 m window, 260 m so no) sits in the 18(b) space on page 22. The physics and values match the mark scheme, the blocks need re-anchoring to their printed spaces."],
        ["Q11(b)", "2", "Draw",
         "The labels R (normal reaction) and F (magnetic force) match the mark scheme accepted names. Arrow directions and the length condition R longer than W are strokes and need a visual check."],
        ["Q13(a)", "2", "Draw",
         "The reaction label uses the mark scheme wording verbatim. The leftward arrow and its required position below the screw need a visual check."],
        ["Q16(a)", "4", "Draw",
         "The scale (1 cm to 10 N), the force labels and the final 55 N are correct, inside the mark scheme range 55 \u00b1 2 N. The two vector lines and the tension direction need a visual check."],
        ["Q19(a)", "1", "Minor",
         "The mark scheme point (the viscosity decreases with temperature) is verbatim, and the added clause about the terminal velocity changing is self-written but needed to answer the question. Acceptable as it stands, trim only if a strict pass is wanted."]
      ]
    },
    {
      heading: "6. January 2022 Findings (WPH11/01 2201)",
      intro: "The January 2022 paper matches all ten letters and has 21 of 24 parts fully verbatim, including a model six point linked answer at question 14. Two parts drift in wording and two examiner notes quote acceptance policy the mark scheme does not state.",
      caption: "Table 5  January 2022 items",
      header: ["Part", "Marks", "Verdict", "Finding"],
      rows: [
        ["Q11(b)(ii)", "3", "Partial (wrong context)",
         "The calculation is mark scheme exact, but the clause 'and the rocket adds momentum' has no referent, the question has no rocket and the extra momentum comes from asteroid B being absorbed. Replace the clause with asteroid wording or delete it."],
        ["Q17(c)", "4", "Partial",
         "All four mark scheme points are covered, but about forty percent of the text is self-written, for example 'a lower temperature makes the liquid more viscous' where the mark scheme reads 'lower temperature so viscosity is greater'. Rewrite the part from the four mark scheme sentences."],
        ["Q12(b) note", "4", "Ungrounded note",
         "The light blue note offers P = Fv with v = 40.0 \u00f7 30.0 as an alternative route. The mark scheme route is the resultant force, then \u0394W = F\u0394x, then P = W / t. Re-ground the note on the mark scheme route or delete it."],
        ["Q13(b)(ii) note", "3", "Ungrounded note",
         "The note quotes 1.3 to 1.4 \u00d7 10{^8} Pa accepted. The mark scheme states only E = 1.4 \u00d7 10{^8} Pa (ecf from (a) and (b)(i)). Quote the mark scheme tolerance or delete the lower bound."],
        ["Q16(d)", "4", "Draw",
         "The labels 8.0 cm s{^-1} and L \u2212 5 are correct and satisfy the fourth mark scheme point. The curve shape (initially decreasing positive gradient, starting at v = 0 and a non-zero length, levelling off at length L) is drawn strokes and needs a visual check."]
      ]
    },
    {
      heading: "7. June 2021 Findings (WPH11/01 2106)",
      intro: "The June 2021 paper is the strongest result in the audit. 24 of 25 parts are fully verbatim, all ten letters match, and the starred question 15 covers all six indicative content points nearly word for word. What remains are one trailing clause, two ungrounded examiner notes and three answer boxes rounded differently from the mark scheme.",
      caption: "Table 6  June 2021 items",
      header: ["Part", "Marks", "Verdict", "Finding"],
      rows: [
        ["Q13(a)(ii)", "2", "Partial",
         "Both mark scheme points are covered, but the trailing clause 'which is the mass of the displaced seawater, as the value states' is self-written and makes up about a third of the answer. Delete it or replace it with mark scheme wording."],
        ["Q11(b) note", "2", "Ungrounded note",
         "The note quotes 2.44 to 2.45 m s{^-1} accepted. The mark scheme states only v = 2.44 m s{^-1} (allow ecf from (a)). Quote the mark scheme line."],
        ["Q18(c)(iii) note", "2", "Ungrounded note",
         "The note quotes about 96 to 103 Pa s for k in the accepted range. The mark scheme states \u03b7 = 99 Pa s (allow ecf from (c)(ii)) and gives no range."],
        ["Q13(b)(ii) box", "2", "Rounding",
         "The answer box reads 1.2 \u00d7 10{^5} kg while the mark scheme answer line reads 1 \u00d7 10{^5} kg. The ink line above the box already shows the mark scheme example value 1.17 \u00d7 10{^5} kg. Conform the box."],
        ["Q14(b) box", "3", "Rounding",
         "The box reads 3.9 \u00d7 10{^2} N while the mark scheme answer reads 3.88 \u00d7 10{^2} N. Conform the box."],
        ["Q17(b)(iii) box", "2", "Rounding",
         "The box reads 23 J while the mark scheme answer reads 23.1 J, which the ink line itself already shows. Conform the box."],
        ["Q18(c)(ii) triangle", "3", "Draw (minor)",
         "The quoted triangle readings make the gradient mark verifiable and the value 6.0 m{^-1} s{^-1} sits inside the mark scheme range 5.8 to 6.2. The drawn triangle itself is strokes and needs a visual check."]
      ]
    },
    {
      heading: "8. January 2021 Findings (WPH11/01 2101)",
      intro: "The January 2021 paper has 20 of 22 parts fully verbatim and matching letters, and its explanation parts (14(b), 14(c) and 15) are essentially word for word mark scheme text. It also carries the only wrong side note in the five papers and the largest share of ungrounded examiner notes.",
      caption: "Table 7  January 2021 items",
      header: ["Part", "Marks", "Verdict", "Finding"],
      rows: [
        ["Q7 note", "1", "Wrong physics",
         "The note ends 'since the bearing is not yet in the oil at V or W'. The mark scheme rejects A because the bearing is not in the oil at V, but rejects B and D because it has not reached terminal velocity at W, which is inside the oil. The chosen letter C is correct. Rewrite the note to the mark scheme reason."],
        ["Q13(b) note", "5", "Ungrounded note, wrong value",
         "The note claims 'with u = 17.3 from (a) the height is 3.3 m'. By the same method that setup gives about 3.6 m, so the quoted value is wrong as well as unlisted. Correct it or delete the note."],
        ["Q12(b) note", "3", "Ungrounded note",
         "The note quotes 3.4 to 3.5 kW accepted (ecf from (a)). The mark scheme gives Power input = 3500 W and no range."],
        ["Q16(b)(ii) note", "4", "Ungrounded note",
         "The note quotes breaking stress 1260 to 1300 MPa and F in the range 2.5 to 2.6 \u00d7 10{^4} N. The mark scheme states only breaking stress read from graph and F = 2.6 \u00d7 10{^4} N."],
        ["Q15 diagram note", "6", "Ungrounded note",
         "The stage diagram note 'a = 0 here, cord pull = W, KE max' is physically correct but is not an alternative the mark scheme lists. Keep it only if it is meant as commentary, otherwise delete it."],
        ["Q18(a) part and note", "2", "Draw + ungrounded note",
         "The labels W and D are present and match the mark scheme points. Arrow directions are strokes and need a visual check, and the note 'arrows to scale' quotes a requirement the mark scheme does not state for this part."],
        ["Q11(a)", "2", "Draw",
         "The force labels (950 N, 650 N, 250 N, R) are present at sensible positions. The three downward arrows and the upward reaction arrow need a visual check."]
      ]
    }
  ],

  fixes: {
    intro: "No changes have been made to any published paper. The items below are ordered by priority. P1 covers content that could teach a student something wrong, P2 covers wording that falls short of the copy the mark scheme standard, P3 covers examiner notes and answer boxes that should quote the mark scheme exactly, and P4 is a visual pass over drawn content. When approval is given, each item is a small edit in the generator script of the paper concerned, followed by the usual generate, lint, render and publish checks. In total this is about 30 small edits and one visual pass, no full rewrites are needed.",
    caption: "Table 8  Consolidated fix list",
    header: ["Priority", "Paper", "Item", "Action"],
    rows: [
      ["P1", "January 2021", "Q7 side note",
       "Rewrite with the mark scheme reason, the bearing is in the oil at W but has not reached terminal velocity there."],
      ["P1", "June 2022", "Q18(b) and Q18(c)",
       "Swap the two ink blocks back into their printed answer spaces."],
      ["P1", "January 2021", "Q13(b) examiner note",
       "Correct 3.3 m to about 3.6 m, or delete the note."],
      ["P1", "October 2022", "Q19(b)(i) answer line",
       "Change 1.9 \u00d7 10{^4} J to 2.0 \u00d7 10{^4} J, the mark scheme answer."],
      ["P1", "January 2022", "Q11(b)(ii)",
       "Replace the rocket clause with the asteroid B wording."],
      ["P2", "October 2022", "Q17(b) bridge sentence",
       "Trim onto the mark scheme wording, terminal velocity reduces with increasing depth."],
      ["P2", "October 2022", "Q18(b) closing sentence",
       "Delete, or replace with mark scheme wording."],
      ["P2", "January 2022", "Q17(c)",
       "Rewrite from the four mark scheme sentences."],
      ["P2", "June 2021", "Q13(a)(ii) trailing clause",
       "Delete, or replace with mark scheme wording."],
      ["P2", "October 2022", "Q4 side note",
       "Reword so the reasoning matches option A and the mark scheme rejection of D."],
      ["P3", "January 2022", "Q12(b) and Q13(b)(ii) notes",
       "Re-ground on the mark scheme route and tolerance, or delete."],
      ["P3", "June 2021", "Q11(b) and Q18(c)(iii) notes",
       "Quote the mark scheme lines, or delete."],
      ["P3", "June 2021", "Q13(b)(ii), Q14(b), Q17(b)(iii) boxes",
       "Conform the three boxes to 1 \u00d7 10{^5} kg, 3.88 \u00d7 10{^2} N and 23.1 J."],
      ["P3", "January 2021", "Q12(b), Q16(b)(ii), Q15, Q18(a) notes",
       "Quote mark scheme tolerances where they exist, otherwise delete."],
      ["P4", "All five", "7 drawn parts",
       "Visual pass, October 2022 Q18(a), June 2022 Q11(b), Q13(a), Q16(a), January 2022 Q16(d), January 2021 Q11(a) and Q18(a)."]
    ]
  },

  appendix: {
    intro: "The verdict categories used in this report mean the following. They were applied part by part, with the mark scheme text for that part quoted and matched against the ink answer before a verdict was assigned.",
    caption: "Table 9  Verdict categories",
    header: ["Category", "Definition"],
    rows: [
      ["Verbatim OK", "The answer is composed of mark scheme sentences joined with connecting words, with all or nearly all marking points covered."],
      ["Partial", "Mark scheme wording is mixed with self-written text, or one or more marking points are missing, while the physics stays correct."],
      ["Invented", "The answer is mostly self-written text that does not come from the mark scheme. No part in any of the five papers fell in this category."],
      ["Wrong value", "A printed value contradicts the mark scheme answer line while the working itself may still be correct."],
      ["Draw", "The required answer includes arrows, a curve or a triangle that text extraction cannot see, so the part needs a visual check rather than a text edit."],
      ["Ungrounded note", "A light blue examiner note quotes an acceptance range, route or requirement that the mark scheme does not state. The physics is usually right, the wording is not traceable to the mark scheme."],
      ["Placement", "Ink written in the wrong printed answer space."]
    ],
    closing: "Sources for this audit were the five solved PDFs as published and the five official mark scheme PDFs for the same sessions. Extraction snapshots of both layers are kept under the project audit folder, so every quote in this report can be traced back to a page and span. The audit covers text content only, page images were not re-rendered for it, and drawn elements are handled through the draw category described above."
  }
};
