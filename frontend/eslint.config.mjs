import next from "eslint-config-next/core-web-vitals";
export default [
  ...next,
  { ignores: [".next/**", "test-results/**", "playwright-report/**"] },
  {
    rules: {
      "react-hooks/set-state-in-effect": "off",
      "react-hooks/immutability": "off",
    },
  },
];
