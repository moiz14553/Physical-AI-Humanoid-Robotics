import React from 'react';
import Chatbot from '@site/src/components/chatbot'; // Check karein 'chatbot' folder ka name lowercase hai ya uppercase

export default function Root({children}) {
  return (
    <>
      {children}
      <Chatbot />
    </>
  );
}