import React from 'react';
import { motion } from 'framer-motion';
// import { TrendingUp, TrendingDown } from 'lucide-react';

const StatsCard = ({ 
  title, 
  value, 
  icon: Icon, 
  trend, 
  trendUp = true, 
  className = "bg-white",
  loading = false 
}) => {
  if (loading) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-3/4 mb-3"></div>
          <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
          <div className="h-3 bg-gray-200 rounded w-1/4"></div>
        </div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      className={`rounded-lg p-6 shadow-sm border border-gray-200 ${className}`}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium opacity-90 mb-1">
            {title}
          </p>
          <p className="text-2xl font-bold mb-2">
            {typeof value === 'number' ? value.toLocaleString() : value}
          </p>
          {/* {trend && (
            <div className="flex items-center text-sm opacity-75">
              {trendUp ? (
                <TrendingUp className="w-4 h-4 mr-1" />
              ) : (
                <TrendingDown className="w-4 h-4 mr-1" />
              )}
              <span>{trend}</span>
            </div>
          )} */}
        </div>
        
        {Icon && (
          <div className="opacity-80">
            <Icon className="w-8 h-8" />
          </div>
        )}
      </div>
    </motion.div>
  );
};

export default StatsCard;
