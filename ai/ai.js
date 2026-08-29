/**
 * ============================================================================
 * AI-POWERED RECOMMENDATION ENGINE FOR IDENTIFYING APPLICABLE
 * INDIAN STANDARDS (BIS) FOR PROCUREMENT SPECIFICATIONS
 * ============================================================================
 *
 * PROBLEM STATEMENT
 * ------------------
 * Government and PSU procurement (e.g. via GeM — Government e-Marketplace)
 * requires every item description / technical specification to conform to
 * the relevant Bureau of Indian Standards (BIS) code. Procurement officers
 * and vendors currently identify the applicable IS standard manually, which
 * is slow, inconsistent, and error-prone — especially for buyers unfamiliar
 * with the BIS catalogue. Wrong or missing standard citations lead to
 * non-compliant tenders, rejected bids, and downstream quality/safety risk.
 *
 * OBJECTIVE
 * ---------
 * Given a free-text procurement/product specification, automatically:
 *   1. Understand the text and extract the product type, materials, and
 *      technical specifications mentioned.
 *   2. Match those requirements against a database of Indian Standards.
 *   3. Rank the most applicable IS standards.
 *   4. Return a confidence/match score for each.
 *   5. Explain, in plain language, why each standard was recommended.
 *   6. Flag requirements the buyer mentioned that no matched standard
 *      covers (a compliance gap).
 *   7. Flag whether BIS Compulsory Registration Scheme (CRS) certification
 *      applies — critical for electronics/IT goods procurement.
 *   8. Surface related/cross-referenced standards (e.g. an IS standard
 *      that is the Indian adoption of an ISO/IEC standard).
 *
 * SCOPE (this reference implementation)
 * --------------------------------------
 * This file reuses the generic matching engine already built in
 * `standards-recommendation-engine.js` (keyword/phrase overlap, industry
 * alignment, requirement-category coverage, confidence scoring, gap
 * detection, cross-reference resolution) and simply swaps in a database of
 * real Bureau of Indian Standards entries plus a BIS-CRS flag. In a
 * production system, `INDIAN_STANDARDS_DB` would be replaced by a live
 * feed from the BIS "Standards & Certification" database / GeM catalogue,
 * and the matching layer would likely add embeddings-based semantic
 * search on top of the keyword layer used here.
 * ============================================================================
 */

'use strict';

const { StandardsRecommendationEngine } = require('./standards-recommendation-engine.js');

/* ----------------------------------------------------------------------- *
 * INDIAN STANDARDS (BIS) DATABASE
 * A representative sample across construction, structural steel, general
 * engineering, electrical/electronics, water, and management-system
 * standards commonly cited in Indian government procurement.
 * ----------------------------------------------------------------------- */

const INDIAN_STANDARDS_DB = [
  {
    id: 'is-2062',
    code: 'IS 2062:2011',
    title: 'Hot Rolled Medium and High Tensile Structural Steel — Specification',
    category: 'material',
    industries: ['construction', 'manufacturing', 'general'],
    keywords: ['structural steel', 'ms steel', 'mild steel', 'hot rolled', 'steel plate',
      'steel angle', 'steel channel', 'steel section', 'yield strength', 'tensile strength'],
    requiredSpecs: ['material-composition', 'mechanical-properties'],
    crossReferences: ['is-800', 'is-1852'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-800',
    code: 'IS 800:2007',
    title: 'General Construction in Steel — Code of Practice',
    category: 'construction',
    industries: ['construction'],
    keywords: ['steel construction', 'structural design', 'steel building', 'fabrication',
      'welded joint', 'bolted connection', 'load bearing', 'structural steel'],
    requiredSpecs: ['mechanical-properties', 'documentation'],
    crossReferences: ['is-2062', 'is-816'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-456',
    code: 'IS 456:2000',
    title: 'Plain and Reinforced Concrete — Code of Practice',
    category: 'construction',
    industries: ['construction'],
    keywords: ['reinforced concrete', 'rcc', 'concrete mix', 'cement concrete', 'concrete grade',
      'plain concrete', 'formwork', 'curing'],
    requiredSpecs: ['material-composition', 'mechanical-properties', 'documentation'],
    crossReferences: ['is-383', 'is-1786', 'is-8112'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-1786',
    code: 'IS 1786:2008',
    title: 'High Strength Deformed Steel Bars and Wires for Concrete Reinforcement — Specification',
    category: 'material',
    industries: ['construction'],
    keywords: ['reinforcement bar', 'tmt bar', 'rebar', 'deformed steel bar', 'concrete reinforcement',
      'steel wire', 'fe500', 'fe415'],
    requiredSpecs: ['material-composition', 'mechanical-properties'],
    crossReferences: ['is-456', 'is-2062'],
    bisCertificationMandatory: true
  },
  {
    id: 'is-383',
    code: 'IS 383:2016',
    title: 'Coarse and Fine Aggregate for Concrete — Specification',
    category: 'material',
    industries: ['construction'],
    keywords: ['aggregate', 'coarse aggregate', 'fine aggregate', 'sand', 'gravel', 'concrete material'],
    requiredSpecs: ['material-composition'],
    crossReferences: ['is-456'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-1239',
    code: 'IS 1239 (Part 1):2004',
    title: 'Mild Steel Tubes, Tubulars and Other Wrought Steel Fittings — Steel Tubes',
    category: 'material',
    industries: ['construction', 'manufacturing'],
    keywords: ['steel tube', 'steel pipe', 'ms pipe', 'pipe fitting', 'tubular', 'plumbing pipe',
      'galvanized pipe'],
    requiredSpecs: ['material-composition', 'dimensional-tolerance'],
    crossReferences: ['is-2062'],
    bisCertificationMandatory: true
  },
  {
    id: 'is-733',
    code: 'IS 733:1983',
    title: 'Wrought Aluminium and Aluminium Alloy Bars, Rods and Sections — Specification',
    category: 'material',
    industries: ['manufacturing', 'construction'],
    keywords: ['aluminium', 'aluminum', 'aluminium bar', 'aluminium rod', 'aluminium section',
      'alloy bar'],
    requiredSpecs: ['material-composition', 'mechanical-properties'],
    crossReferences: [],
    bisCertificationMandatory: false
  },
  {
    id: 'is-10500',
    code: 'IS 10500:2012',
    title: 'Drinking Water — Specification',
    category: 'testing',
    industries: ['general', 'construction'],
    keywords: ['drinking water', 'potable water', 'water quality', 'water supply', 'water testing'],
    requiredSpecs: ['environmental-compliance', 'durability-testing'],
    crossReferences: ['is-3025'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-3025',
    code: 'IS 3025',
    title: 'Methods of Sampling and Test (Physical and Chemical) for Water and Wastewater',
    category: 'testing',
    industries: ['general', 'chemical'],
    keywords: ['water testing', 'wastewater', 'water sample', 'chemical test', 'physical test'],
    requiredSpecs: ['durability-testing', 'environmental-compliance'],
    crossReferences: ['is-10500'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-iso-9001',
    code: 'IS/ISO 9001:2015',
    title: 'Quality Management Systems — Requirements (Indian adoption of ISO 9001)',
    category: 'quality-management',
    industries: ['general', 'manufacturing', 'construction', 'electronics', 'automotive'],
    keywords: ['quality management', 'qms', 'quality certified', 'process audit', 'traceability',
      'continuous improvement', 'supplier quality'],
    requiredSpecs: ['quality-system', 'documentation', 'traceability'],
    crossReferences: ['is-iso-14001'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-iso-14001',
    code: 'IS/ISO 14001:2015',
    title: 'Environmental Management Systems — Requirements (Indian adoption of ISO 14001)',
    category: 'environmental',
    industries: ['general', 'manufacturing', 'construction', 'chemical'],
    keywords: ['environmental management', 'sustainability', 'emissions', 'waste management',
      'eco-friendly', 'environmental compliance'],
    requiredSpecs: ['environmental-compliance'],
    crossReferences: ['is-iso-9001'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-302-1',
    code: 'IS 302 (Part 1):2008',
    title: 'Safety of Household and Similar Electrical Appliances — General Requirements (based on IEC 60335)',
    category: 'safety',
    industries: ['electronics', 'general'],
    keywords: ['household appliance', 'electrical appliance', 'appliance safety', 'electrical safety',
      'insulation', 'leakage current', 'consumer electronics'],
    requiredSpecs: ['electrical-safety'],
    crossReferences: ['is-13947'],
    bisCertificationMandatory: true
  },
  {
    id: 'is-13947',
    code: 'IS/IEC 60947 (IS 13947)',
    title: 'Low-Voltage Switchgear and Controlgear',
    category: 'safety',
    industries: ['electronics', 'manufacturing', 'construction'],
    keywords: ['switchgear', 'controlgear', 'circuit breaker', 'low voltage', 'electrical panel',
      'contactor', 'switch'],
    requiredSpecs: ['electrical-safety'],
    crossReferences: ['is-302-1'],
    bisCertificationMandatory: true
  },
  {
    id: 'is-4218',
    code: 'IS 4218',
    title: 'ISO General Purpose Metric Screw Threads',
    category: 'dimensional',
    industries: ['manufacturing', 'general'],
    keywords: ['screw thread', 'metric thread', 'bolt', 'nut', 'fastener', 'thread specification'],
    requiredSpecs: ['dimensional-tolerance'],
    crossReferences: [],
    bisCertificationMandatory: false
  },
  {
    id: 'is-15000',
    code: 'IS 15000',
    title: 'Hazard Analysis and Critical Control Point (HACCP) System — Requirements',
    category: 'quality-management',
    industries: ['general'],
    keywords: ['haccp', 'food safety', 'food handling', 'critical control point', 'hygiene'],
    requiredSpecs: ['quality-system', 'documentation'],
    crossReferences: ['is-iso-9001'],
    bisCertificationMandatory: false
  },
  {
    id: 'is-16046',
    code: 'IS 16046 (Part 1)',
    title: 'Secondary Cells and Batteries Containing Alkaline or Other Non-Acid Electrolytes — Lithium Ion Cells',
    category: 'safety',
    industries: ['electronics', 'automotive'],
    keywords: ['lithium ion', 'lithium battery', 'battery cell', 'ev battery', 'rechargeable battery'],
    requiredSpecs: ['electrical-safety', 'durability-testing'],
    crossReferences: [],
    bisCertificationMandatory: true
  }
];

/* ----------------------------------------------------------------------- *
 * Thin wrapper that adds the BIS-CRS (Compulsory Registration Scheme)
 * flag to the base engine's recommendations — this is the one piece of
 * output that is specific to Indian procurement and not present in the
 * generic international-standards engine.
 * ----------------------------------------------------------------------- */

class IndianStandardsRecommendationEngine extends StandardsRecommendationEngine {
  constructor() {
    super(INDIAN_STANDARDS_DB);
  }

  recommend(procurementText, topN = 5) {
    const report = super.recommend(procurementText, topN);

    report.recommendations = report.recommendations.map(r => {
      const standard = INDIAN_STANDARDS_DB.find(s => s.id === r.id);
      const bisCertificationMandatory = !!(standard && standard.bisCertificationMandatory);
      return {
        ...r,
        bisCertificationMandatory,
        explanation: bisCertificationMandatory
          ? [...r.explanation, 'This product category falls under BIS Compulsory Registration Scheme (CRS) — vendor must hold a valid BIS/CRS licence to be eligible for procurement.']
          : r.explanation
      };
    });

    return report;
  }
}

/* ----------------------------------------------------------------------- *
 * DEMO
 * ----------------------------------------------------------------------- */

function printReport(report) {
  console.log('\n================ GeM PROCUREMENT ANALYSIS ================');
  console.log('Detected industries:      ', report.extractedRequirements.industries.join(', ') || 'none detected');
  console.log('Materials mentioned:      ', report.extractedRequirements.materials.join(', ') || 'none detected');
  console.log('Standards cited by buyer: ', report.extractedRequirements.explicitlyCitedStandards.join(', ') || 'none');
  console.log('Dimensional specs found:  ', report.extractedRequirements.dimensionalSpecs.join(', ') || 'none');
  console.log('Requirement categories:   ', report.extractedRequirements.requirementCategoriesDetected.join(', ') || 'none');

  console.log('\n---------------- TOP RECOMMENDED INDIAN STANDARDS ----------------');
  report.recommendations.forEach((r, i) => {
    console.log(`\n${i + 1}. ${r.code} — ${r.title}`);
    console.log(`   Confidence: ${r.confidence}%`);
    console.log(`   BIS-CRS mandatory: ${r.bisCertificationMandatory ? 'YES' : 'No'}`);
    console.log(`   Why: ${r.explanation.join(' ')}`);
  });

  console.log('\n---------------- MISSING / UNCOVERED REQUIREMENTS ----------------');
  if (report.missingRequirements.length === 0) {
    console.log('None detected — all inferred requirement categories are covered.');
  } else {
    report.missingRequirements.forEach(m => console.log(`- [${m.requirementCategory}] ${m.note}`));
  }

  console.log('\n---------------- RELATED / CROSS-REFERENCED STANDARDS ----------------');
  if (report.relatedStandards.length === 0) {
    console.log('No additional cross-references found.');
  } else {
    report.relatedStandards.forEach(r => {
      const relatedLabel = Array.isArray(r.relatedTo) && r.relatedTo.length > 0
        ? r.relatedTo.join(', ')
        : 'general reference';
      console.log(`- ${r.code} — ${r.title} (related to: ${relatedLabel})`);
    });
  }
  console.log('\n============================================================\n');
}

if (require.main === module) {
  const engine = new IndianStandardsRecommendationEngine();

  const sampleGeMSpec = `
    Supply and installation of MS structural steel angles and channels for
    warehouse frame, IS 2062 grade, with reinforced cement concrete
    foundation work. TMT reinforcement bars required for the RCC footing.
    Site drinking water connection must meet potable water standards.
    Vendor must be ISO 9001 certified with full documentation and
    traceability. Also supply low-voltage electrical switchgear panels
    for the site office.
  `;

  const report = engine.recommend(sampleGeMSpec, 6);
  printReport(report);
}

module.exports = {
  IndianStandardsRecommendationEngine,
  INDIAN_STANDARDS_DB
};
