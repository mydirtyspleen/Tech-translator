// Regex Engine Module
export const patterns = [
  {
    name: "Email Validator",
    regex: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
    description: "Standard RFC 5322 email validation"
  },
  {
    name: "API Endpoint Matcher",
    regex: "^/api/v[0-9]+/[a-zA-Z0-9_-]+$",
    description: "Matches versioned API routes"
  },
  {
    name: "JWT Token Detector",
    regex: "eyJ[A-Za-z0-9-_=]+\\.[A-Za-z0-9-_=]+\\.?[A-Za-z0-9-_.+/=]*",
    description: "Detects potential JWT tokens in logs or code"
  }
];

export const match = (text: string) => {
  return patterns.filter(p => new RegExp(p.regex).test(text));
};
