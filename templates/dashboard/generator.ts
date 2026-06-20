interface GeneratorFileMap {
    [filename: string]: string;
}

export function generate(): GeneratorFileMap {
    const files: GeneratorFileMap = {
        "dashboard.tsx": `// Analytics Recharts interface
import React from 'react';
import data from './data.json';

export const AnalyticsDashboard = () => {
  return (
    <div className='p-8 text-white bg-gray-900 min-h-screen'>
      <h3 className='text-2xl font-bold mb-6'>Cloud Revenue Analytics</h3>
      <div className='grid grid-cols-1 md:grid-cols-3 gap-4'>
        <div className='p-6 bg-white/5 rounded-xl border border-white/10'>
          <div className='text-sm text-gray-400'>Daily Volume</div>
          <div className='text-3xl font-bold'>$42,400</div>
        </div>
        <div className='p-6 bg-white/5 rounded-xl border border-white/10'>
          <div className='text-sm text-gray-400'>Active Users</div>
          <div className='text-3xl font-bold'>{data.metrics.activeUsers}</div>
        </div>
        <div className='p-6 bg-white/5 rounded-xl border border-white/10'>
          <div className='text-sm text-gray-400'>Conversion Rate</div>
          <div className='text-3xl font-bold'>{data.metrics.conversionRate}%</div>
        </div>
      </div>
    </div>
  );
};
`,
        "package.json": `{
  "name": "dashboard-module",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "recharts": "^2.10.3",
    "lucide-react": "^0.292.0"
  }
}
`,
        "README.md": `# Analytics Dashboard
A modular dashboard component built with React, Recharts, and Tailwind CSS.

## Setup
Run \`npm install\` to install dependencies.
`,
        "data.json": `{
  "metrics": {
    "activeUsers": 12450,
    "conversionRate": 4.2
  }
}
`
    };
    return files;
}