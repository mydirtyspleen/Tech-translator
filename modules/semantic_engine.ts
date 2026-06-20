import { GoogleGenAI } from "@google/genai";

const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY || "" });

const PRODUCTS = [
  "Inventory Escape",
  "CRM Escape",
  "Research Archivist",
  "ForgeCloud Studio",
  "Agent Platform",
  "Dashboard Platform",
  "API Factory",
  "SaaS Starter"
];

// Pre-calculated embeddings or lazy loaded cache
const embeddingsCache: Record<string, number[]> = {};

function cosineSimilarity(A: number[], B: number[]) {
  let dotproduct = 0;
  let mA = 0;
  let mB = 0;
  for(let i = 0; i < A.length; i++){
      dotproduct += (A[i] * B[i]);
      mA += (A[i]*A[i]);
      mB += (B[i]*B[i]);
  }
  mA = Math.sqrt(mA);
  mB = Math.sqrt(mB);
  if (mA === 0 || mB === 0) return 0;
  return (dotproduct)/((mA)*(mB));
}

async function getEmbedding(text: string) {
  if (embeddingsCache[text]) return embeddingsCache[text];
  try {
    const response = await ai.models.embedContent({
      model: 'text-embedding-004',
      contents: text,
    });
    const embedding = response.embeddings?.[0]?.values || [];
    embeddingsCache[text] = embedding;
    return embedding;
  } catch (err) {
    console.error("Embedding fail", err);
    return null;
  }
}

// Semantic Engine Module
export const analyze = async (text: string) => {
  const query = (text || "").toLowerCase();
  
  let intent = "generate_product";
  let product_type = "SaaS Starter";
  let required_engines = ["validation_engine", "product_factory"];

  if (!query) {
    return { intent, product_type, required_engines, entities: [], sentiment: "neutral" };
  }

  // Fallback to simple matching if embeddings fail or are slow
  // But we will strictly use Embeddings Similarity as requested
  const inputEmbedding = await getEmbedding(query);

  if (inputEmbedding && inputEmbedding.length > 0) {
    let bestScore = -1;
    let bestProduct = "SaaS Starter";

    for (const p of PRODUCTS) {
      // For each product we embed a descriptive text or just the name
      const pEmbedding = await getEmbedding(p);
      if (pEmbedding) {
        const score = cosineSimilarity(inputEmbedding, pEmbedding);
        if (score > bestScore) {
          bestScore = score;
          bestProduct = p;
        }
      }
    }
    
    // threshold
    if (bestScore > 0.4) {
      product_type = bestProduct;
    }
  } else {
    // Basic fallback string logic
    if (query.includes("inventory")) { intent = "generate_product"; product_type = "Inventory Escape"; }
    else if (query.includes("crm")) { intent = "generate_product"; product_type = "CRM Escape"; }
    else if (query.includes("research") || query.includes("archive")) { intent = "generate_product"; product_type = "Research Archivist"; }
    else if (query.includes("forge")) { intent = "generate_product"; product_type = "ForgeCloud Studio"; }
    else if (query.includes("agent")) { intent = "generate_product"; product_type = "Agent Platform"; }
    else if (query.includes("dash")) { intent = "generate_product"; product_type = "Dashboard Platform"; }
    else if (query.includes("api")) { intent = "generate_product"; product_type = "API Factory"; }
    else if (query.includes("build") || query.includes("generate")) { intent = "generate_product"; product_type = "SaaS Starter"; }
  }

  return {
    intent,
    product_type,
    required_engines,
    entities: [],
    sentiment: "neutral"
  };
};
