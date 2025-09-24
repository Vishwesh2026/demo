import React from 'react';
import { motion } from 'framer-motion';

const RealTimeIndicator = ({ connected }) => {
  return (
    <motion.div 
      className="flex items-center"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      <motion.div
        className={`w-2 h-2 rounded-full mr-2 ${
          connected ? 'bg-green-500' : 'bg-red-500'
        }`}
        animate={connected ? {
          scale: [1, 1.2, 1],
          opacity: [1, 0.7, 1]
        } : {
          scale: 1,
          opacity: 1
        }}
        transition={{
          duration: 2,
          repeat: connected ? Infinity : 0,
          ease: "easeInOut"
        }}
      />
      {/* <span className={`text-xs font-medium ${
        connected ? 'text-green-600' : 'text-red-600'
      }`}>
        {connected ? 'Live' : 'Offline'}
      </span> */}
    </motion.div>
  );
};

export default RealTimeIndicator;