import React, { useState, useEffect, useRef } from 'react';
import styles from './styles.module.css';

export default function Chatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  
  // Auto-scroll ke liye ref
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    // 1. User message ko screen par add karein
    const userMsg = { text: input, sender: 'user' };
    setMessages((prev) => [...prev, userMsg]);
    
    const currentInput = input;
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: currentInput }),
      });
      
      const data = await response.json();
      
      // 2. Backend se jawab lein (data.answer)
      const botReply = data.answer || data.error || "Mafi chahta hoon, main is waqt jawab nahi de sakta.";
      
      setMessages((prev) => [...prev, { text: botReply, sender: 'bot' }]);
    } catch (error) {
      setMessages((prev) => [...prev, { text: "Backend server se rabta nahi ho pa raha!", sender: 'bot' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.wrapper}>
      {/* Floating Button */}
      <button className={styles.toggleBtn} onClick={() => setIsOpen(!isOpen)}>
        {isOpen ? '✖' : '💬'}
      </button>

      {/* Chat Window */}
      {isOpen && (
        <div className={styles.chatBox}>
          <div className={styles.header}>Robotics AI Assistant</div>
          
          <div className={styles.messages}>
            {messages.length === 0 && (
              <div className={styles.botMsg}>Assalam-o-Alaikum! Main Robotics book assistant hoon. Main aapki kya madad kar sakta hoon?</div>
            )}
            
            {messages.map((m, i) => (
              <div key={i} className={m.sender === 'user' ? styles.userMsg : styles.botMsg}>
                {m.text}
              </div>
            ))}
            
            {loading && <div className={styles.botMsg}>Sawal ka jawab dhoonda ja raha hai...</div>}
            <div ref={messagesEndRef} />
          </div>

          <div className={styles.inputArea}>
            <input 
              value={input} 
              onChange={(e) => setInput(e.target.value)} 
              onKeyPress={(e) => e.key === 'Enter' && handleSend()} 
              placeholder="Sawal poochein..." 
            />
            <button onClick={handleSend} disabled={loading}>
              {loading ? '...' : 'Bhejein'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}