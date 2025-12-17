import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  TextField,
  IconButton,
  Paper,
  Typography,
  CircularProgress,
  Alert,
  Stack,
  Button,
} from '@mui/material';
import {
  Send as SendIcon,
  SmartToy as BotIcon,
} from '@mui/icons-material';
import { useChat } from '../contexts/ChatContext';
import { useAuth } from '../contexts/AuthContext';
import MessageItem from './MessageItem';

const ChatInterface: React.FC = () => {
  const [inputMessage, setInputMessage] = useState('');
  const [showWelcome, setShowWelcome] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);

  const {
    selectedChat,
    messages,
    createChat,
    createChatAndSend,
    sendMessage,
    loading,
    error,
  } = useChat();

  const { user } = useAuth();
  
  // Inject styles once when component mounts
  useEffect(() => {
    if (typeof document !== 'undefined') {
      let styleElement = document.getElementById('chat-interface-styles') as HTMLStyleElement | null;
      if (!styleElement) {
        styleElement = document.createElement('style');
        styleElement.id = 'chat-interface-styles';
        document.head.appendChild(styleElement);
      }
      styleElement.textContent = globalStyles;
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!inputMessage.trim() || loading) return;

    const messageText = inputMessage.trim();
    setInputMessage('');
    setShowWelcome(false);
    
    try {
      // Always use createChatAndSend for consistent behavior
      if (showWelcome || !selectedChat) {
        // Create new chat and send message for welcome screen or no selected chat
        await createChatAndSend(messageText);
      } else {
        // Send message in existing chat
        await sendMessage(messageText);
      }
      setTimeout(scrollToBottom, 100);
    } catch (err) {
      console.error('Failed to send message:', err);
      // Restore input message on error
      setInputMessage(messageText);
    }
  };

  const handlePredefinedQuery = async (query: string) => {
    // Do NOT set input message when clicking pre-defined query
    // setInputMessage(query); - removing this line
    setShowWelcome(false);
    
    try {
      // Use createChatAndSend for seamless chat creation and message sending
      await createChatAndSend(query);
      setTimeout(scrollToBottom, 100);
    } catch (err) {
      console.error('Failed to send predefined query:', err);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e as any);
    }
  };

  const suggestedActions = [
    {
      title: "Printing Issue Resolution",
      subtitle: "Get help with printer-related problems",
      query: "How to fix printing issue in the application?",
      icon: "🔍",
      color: "#ef4444"
    },
    {
      title: "File Verification Guide",
      subtitle: "Check files in HOT FIX and PROD environments",
      query: "How to ensure that required files are present in the HOT FIX and PROD environments before job execution ?\n",
      icon: "📁",
      color: "#10b981"
    },
    {
      title: "Linked Incidents Query",
      subtitle: "Search for incidents linked to PRB0040671",
      query: "List the linked incidents for PRB0040671",
      icon: "🔗",
      color: "#f59e0b"
    }
  ];

  useEffect(() => {
    scrollToBottom();
  }, [messages]);
  
  // Effect to handle showing welcome screen when selected chat changes
  useEffect(() => {
    // Show welcome screen when no chat is selected
    setShowWelcome(!selectedChat);
  }, [selectedChat]);

  if (!selectedChat || showWelcome) {
    return (
      <Box
        sx={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          height: '100vh',
          backgroundColor: '#ffffff',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {/* Animated Background */}
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            overflow: 'hidden',
            zIndex: 0,
          }}
        >
          {/* Floating particles */}
          {[...Array(8)].map((_, i) => (
            <Box
              key={i}
              sx={{
                position: 'absolute',
                width: '3px',
                height: '3px',
                backgroundColor: i % 3 === 0 ? '#F15840' : i % 3 === 1 ? '#ff6b54' : '#082340',
                borderRadius: '50%',
                opacity: 0.4,
                animation: `floatParticle${i} ${6 + i * 1.5}s ease-in-out infinite`,
                left: `${5 + i * 12}%`,
                top: `${10 + i * 8}%`,
              }}
            />
          ))}
          
          {/* Gradient waves */}
          <Box
            sx={{
              position: 'absolute',
              top: '-50%',
              left: '-50%',
              width: '200%',
              height: '200%',
              background: `
                radial-gradient(circle at 20% 50%, rgba(241, 88, 64, 0.04) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(8, 35, 64, 0.03) 0%, transparent 50%),
                radial-gradient(circle at 40% 80%, rgba(241, 88, 64, 0.02) 0%, transparent 50%)
              `,
              animation: 'rotateGradient 25s linear infinite',
            }}
          />
          
          {/* Grid pattern */}
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              backgroundImage: `
                linear-gradient(rgba(8, 35, 64, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(8, 35, 64, 0.03) 1px, transparent 1px)
              `,
              backgroundSize: '60px 60px',
              animation: 'gridMove 20s linear infinite',
              opacity: 0.5,
            }}
          />
        </Box>
        {/* No top bar as per request */}

        {/* Main content area - Greeting */}
        <Box
          sx={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            p: 4,
            textAlign: 'center',
          }}
        >
          <Typography
            variant="h4"
            className="fade-in"
            sx={{
              color: '#082340',
              fontWeight: 600,
              mb: 1,
              fontSize: { xs: '1.75rem', md: '2rem' },
            }}
          >
            Hi {user?.email?.split('@')[0] || 'User'}! 👋
          </Typography>
          
          <Typography
            variant="h5"
            className="slide-up"
            sx={{
              color: '#082340',
              fontWeight: 500,
              mb: 1,
              fontSize: { xs: '1.25rem', md: '1.5rem' },
            }}
          >
            Welcome to <span style={{ color: '#082340', fontWeight: 700 }}>ITSM </span><span style={{ color: '#F15840', fontWeight: 700 }}>Co-Pilot</span>!
          </Typography>
          
          <Typography
            variant="body1"
            className="fade-in"
            sx={{
              color: '#555555',
              mb: 3,
              fontWeight: 400,
              animation: 'fadeIn 0.8s ease-out 0.5s both',
            }}
          >
            Your intelligent IT Service Management assistant powered by AI
          </Typography>

          {/* Suggested action cards */}
          <Box
            className="fade-in"
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr', md: '1fr 1fr 1fr' },
              gap: 2,
              maxWidth: 800,
              width: '100%',
              mb: 2,
              animation: 'fadeIn 1s ease-out 0.8s both',
            }}
          >
            {suggestedActions.map((action, index) => (
              <Paper
          key={index}
          className="itsm-card hover-lift"
          onClick={() => handlePredefinedQuery(action.query)}
          sx={{
            p: 2,
            backgroundColor: '#f8f9fa',
            border: '1px solid #e9ecef',
            borderRadius: 2,
            cursor: 'pointer',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            animation: `slideInUp 0.6s ease-out ${index * 0.1}s both`,
            position: 'relative',
            overflow: 'hidden',
            minHeight: '100px',
            '&:hover': {
              backgroundColor: '#ffffff',
              borderColor: action.color,
              transform: 'translateY(-2px)',
              boxShadow: `0 8px 20px ${action.color}20`,
            },
            '&::before': {
              content: '""',
              position: 'absolute',
              top: 0,
              left: 0,
              width: '3px',
              height: '100%',
              backgroundColor: action.color,
              transition: 'width 0.3s ease',
            },
            '&:hover::before': {
              width: '6px',
            },
          }}
              >
          <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 2, mb: 1.5 }}>
            <Box
              sx={{
                fontSize: '1.2rem',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 32,
                height: 32,
                borderRadius: '8px',
                backgroundColor: `${action.color}15`,
                border: `1px solid ${action.color}30`,
                flexShrink: 0,
              }}
            >
              {action.icon}
            </Box>
            <Box sx={{ flex: 1 }}>
              <Typography
                variant="subtitle2"
                sx={{
            color: '#082340',
            fontWeight: 600,
            fontSize: '0.9rem',
            lineHeight: 1.3,
            mb: 0.5,
                }}
              >
                {action.title}
              </Typography>
              <Typography
                variant="caption"
                sx={{
            color: '#555555',
            fontSize: '0.75rem',
            lineHeight: 1.4,
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
                }}
              >
                {action.subtitle}
              </Typography>
            </Box>
          </Box>
          
          {/* Click indicator */}
          <Box
            sx={{
              position: 'absolute',
              bottom: 8,
              right: 8,
              backgroundColor: `${action.color}20`,
              borderRadius: '6px',
              width: 20,
              height: 20,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              opacity: 0,
              transition: 'opacity 0.3s ease',
              '.itsm-card:hover &': {
                opacity: 1,
              },
            }}
          >
            <SendIcon sx={{ fontSize: 10, color: action.color }} />
          </Box>
              </Paper>
            ))}
          </Box>
        </Box>

        {/* Chat input at bottom */}
        <Box sx={{ 
          p: 0.5, 
          pb: 1, 
          mt: 'auto', 
          zIndex: 1,
          position: 'sticky',
          bottom: 0,
          marginBottom: 0
        }}>
          <Box
            className="fade-in"
            sx={{
              maxWidth: 600,
              mx: 'auto',
              animation: 'slideInUp 0.6s ease-out',
            }}
          >

            {/* Input Form */}
            <Box
              component="form"
              onSubmit={handleSendMessage}
              sx={{
                display: 'flex',
                gap: 1.5,
                alignItems: 'flex-end',
                backgroundColor: '#f8f9fa',
                borderRadius: 2,
                p: 1.25,
                border: '1px solid #e9ecef',
                transition: 'all 0.3s ease',
                '&:hover': {
                  borderColor: '#ced4da',
                },
                '&:focus-within': {
                  borderColor: '#F15840',
                  boxShadow: '0 0 0 3px rgba(241, 88, 64, 0.1)',
                },
              }}
            >
              <TextField
                fullWidth
                multiline
                maxRows={3}
                placeholder="Type your question here..."
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyDown={handleKeyPress}
                disabled={loading}
                variant="standard"
                InputProps={{
                  disableUnderline: true,
                }}
                sx={{
                  '& .MuiInputBase-input': {
                    color: '#333333',
                    fontSize: '0.9rem',
                    lineHeight: 1.4,
                    padding: '8px 0',
                    '&::placeholder': {
                      color: '#888888',
                      opacity: 1,
                    },
                  },
                }}
              />
              
              {/* Action Buttons */}
              <Stack direction="row" spacing={1} alignItems="center">
                <Button
                  type="submit"
                  disabled={!inputMessage.trim() || loading}
                  variant="contained"
                  size="medium"
                  startIcon={loading ? <CircularProgress size={14} color="inherit" /> : <SendIcon />}
                  sx={{
                    backgroundColor: inputMessage.trim() && !loading ? '#10a37f' : '#404040',
                    color: inputMessage.trim() && !loading ? '#ffffff' : '#b3b3b3',
                    minWidth: 100,
                    height: 40,
                    borderRadius: 1.5,
                    fontWeight: 600,
                    textTransform: 'none',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                      backgroundColor: inputMessage.trim() && !loading ? '#0e8a6f' : '#404040',
                      transform: inputMessage.trim() && !loading ? 'translateY(-1px)' : 'none',
                      boxShadow: inputMessage.trim() && !loading ? '0 4px 12px rgba(16, 163, 127, 0.3)' : 'none',
                    },
                    '&:disabled': {
                      backgroundColor: '#404040',
                      color: '#666666',
                    },
                  }}
                >
                  {loading ? 'Sending...' : 'Send'}
                </Button>
              </Stack>
            </Box>

            {/* Helper Text */}
          </Box>
        </Box>

        {/* Coforge logo removed as requested */}
      </Box>
    );
  }

  return (
    <Box
      sx={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        height: '100vh',
        minHeight: '100vh',
        maxHeight: '100vh',
        backgroundColor: '#ffffff',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Enhanced Professional Background Animations */}
      <Box
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          overflow: 'hidden',
          zIndex: 0,
        }}
      >
        {/* Professional Grid Pattern */}
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundImage: `
              linear-gradient(rgba(241, 88, 64, 0.04) 1px, transparent 1px),
              linear-gradient(90deg, rgba(241, 88, 64, 0.04) 1px, transparent 1px)
            `,
            backgroundSize: '40px 40px',
            opacity: 0.4,
            animation: 'gridMove 45s linear infinite',
            pointerEvents: 'none',
          }}
        />

        {/* Enhanced Floating Particles */}
        {[...Array(8)].map((_, i) => (
          <Box
            key={i}
            sx={{
              position: 'absolute',
              width: i % 2 === 0 ? '3px' : '2px',
              height: i % 2 === 0 ? '3px' : '2px',
              backgroundColor: i % 3 === 0 ? '#F15840' : i % 3 === 1 ? '#ff6b54' : '#082340',
              borderRadius: '50%',
              opacity: 0.4,
              animation: `floatParticle${i % 4} ${8 + i * 1.5}s ease-in-out infinite`,
              left: `${10 + i * 11}%`,
              top: `${15 + (i * 12) % 70}%`,
              boxShadow: `0 0 ${i % 2 === 0 ? '6px' : '4px'} rgba(241, 88, 64, 0.2)`,
            }}
          />
        ))}
        
        {/* Professional Wave Gradients */}
        <Box
          sx={{
            position: 'absolute',
            top: '-40%',
            left: '-40%',
            width: '180%',
            height: '180%',
            background: `
              radial-gradient(circle at 25% 25%, rgba(241, 88, 64, 0.05) 0%, transparent 40%),
              radial-gradient(circle at 75% 75%, rgba(8, 35, 64, 0.04) 0%, transparent 35%),
              radial-gradient(circle at 50% 100%, rgba(241, 88, 64, 0.03) 0%, transparent 30%)
            `,
            animation: 'waveFlow 35s ease-in-out infinite',
            pointerEvents: 'none',
          }}
        />

        {/* Rotating Corporate Gradient */}
        <Box
          sx={{
            position: 'absolute',
            top: '-50%',
            left: '-50%',
            width: '200%',
            height: '200%',
            background: `
              conic-gradient(
                from 0deg at 50% 50%,
                transparent 0deg,
                rgba(241, 88, 64, 0.03) 90deg,
                transparent 180deg,
                rgba(8, 35, 64, 0.02) 270deg,
                transparent 360deg
              )
            `,
            animation: 'rotateGradient 60s linear infinite',
            pointerEvents: 'none',
          }}
        />
      </Box>
      {/* No header as per request */}

      {/* Error Alert */}
      {error && (
        <Alert
          severity="error"
          sx={{
            m: 2,
            backgroundColor: '#fff8f8',
            color: '#d32f2f',
            '& .MuiAlert-icon': {
              color: '#ef4444',
            },
          }}
        >
          {error}
        </Alert>
      )}

      {/* Messages Container */}
      <Box
        ref={messagesContainerRef}
        sx={{
          flex: 1, // Take all available space
          overflowY: 'auto',
          overflowX: 'hidden',
          px: 2.5, // Reduced horizontal padding
          py: 2, // Reduced vertical padding
          display: 'flex',
          flexDirection: 'column',
          gap: 1.5, // Reduced gap between messages
          minHeight: 0, // Important for flex child to be scrollable
          height: 'auto',
          scrollBehavior: 'smooth',
          position: 'relative',
          WebkitOverflowScrolling: 'touch', // For better mobile scrolling
          '&::-webkit-scrollbar': {
            width: '8px',
          },
          '&::-webkit-scrollbar-track': {
            background: 'rgba(241, 88, 64, 0.05)',
            borderRadius: '4px',
          },
          '&::-webkit-scrollbar-thumb': {
            background: 'rgba(241, 88, 64, 0.2)',
            borderRadius: '4px',
            '&:hover': {
              background: 'rgba(241, 88, 64, 0.4)',
            },
          },
        }}
      >
        {messages.length === 0 ? (
          <Box
            sx={{
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              textAlign: 'center',
            }}
          >
            <BotIcon sx={{ fontSize: 50, color: '#cccccc', mb: 1.5 }} />
            <Typography variant="body2" sx={{ color: '#666666', fontSize: '0.85rem' }}>
              I'm here to assist with your IT service needs
            </Typography>
          </Box>
        ) : (
          <>
            {messages.map((message, index) => (
              <MessageItem key={`${message.id}-${index}`} message={message} />
            ))}
            <div ref={messagesEndRef} />
          </>
        )}

        {/* Loading Indicator */}
        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'flex-start', mb: 1.5 }}>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1.5,
                px: 2,
                py: 1.5,
                backgroundColor: '#f8f9fa',
                borderRadius: 1.5,
                border: '1px solid #e9ecef',
              }}
            >
              <CircularProgress size={14} sx={{ color: '#F15840' }} />
              <Typography variant="body2" sx={{ color: '#666666', fontSize: '0.85rem' }}>
                Processing...
              </Typography>
            </Box>
          </Box>
        )}
      </Box>

      {/* Message Input */}
      <Box sx={{ 
        p: 0.5, 
        pb: 1, 
        mt: 'auto', 
        borderTop: '1px solid #e9ecef', 
        zIndex: 1,
        position: 'sticky',
        bottom: 0,
        marginBottom: 0
      }}>
        <Box
          component="form"
          onSubmit={handleSendMessage}
          sx={{
            display: 'flex',
            gap: 1.5,
            alignItems: 'flex-end',
            maxWidth: 600,
            mx: 'auto',
            backgroundColor: '#f8f9fa',
            borderRadius: 2,
            p: 1.25,
            border: '1px solid #e9ecef',
            transition: 'all 0.3s ease',
            '&:hover': {
              borderColor: '#ced4da',
            },
            '&:focus-within': {
              borderColor: '#F15840',
              boxShadow: '0 0 0 3px rgba(241, 88, 64, 0.1)',
            },
          }}
        >
          <TextField
            fullWidth
            multiline
            maxRows={3}
            placeholder="Type your question here..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyDown={handleKeyPress}
            disabled={loading}
            variant="standard"
            InputProps={{
              disableUnderline: true,
            }}
            sx={{
              '& .MuiInputBase-input': {
                color: '#333333',
                fontSize: '0.9rem',
                lineHeight: 1.4,
                padding: '8px 0',
                '&::placeholder': {
                  color: '#888888',
                  opacity: 1,
                },
              },
            }}
          />
          
          <Stack direction="row" spacing={1} alignItems="center">
            <Button
              type="submit"
              disabled={!inputMessage.trim() || loading}
              variant="contained"
              size="medium"
              startIcon={loading ? <CircularProgress size={14} color="inherit" /> : <SendIcon />}
              sx={{
                backgroundColor: inputMessage.trim() && !loading ? '#F15840' : '#e0e0e0',
                color: inputMessage.trim() && !loading ? '#ffffff' : '#999999',
                minWidth: 100,
                height: 40,
                borderRadius: 1.5,
                fontWeight: 600,
                textTransform: 'none',
                transition: 'all 0.3s ease',
                '&:hover': {
                  backgroundColor: inputMessage.trim() && !loading ? '#D14535' : '#e0e0e0',
                  transform: inputMessage.trim() && !loading ? 'translateY(-1px)' : 'none',
                  boxShadow: inputMessage.trim() && !loading ? '0 4px 12px rgba(241, 88, 64, 0.3)' : 'none',
                },
                '&:disabled': {
                  backgroundColor: '#404040',
                  color: '#666666',
                },
              }}
            >
              {loading ? 'Sending...' : 'Send'}
            </Button>
          </Stack>
        </Box>
      </Box>

      {/* Coforge logo removed as requested */}
    </Box>
  );
};

// Define CSS animations
const globalStyles = `
  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
  
  @keyframes slideInUp {
    from {
      opacity: 0;
      transform: translateY(30px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  
  @keyframes rotateGradient {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
  
  @keyframes gridMove {
    0% { transform: translate(0, 0); }
    100% { transform: translate(50px, 50px); }
  }
  
  @keyframes floatParticle0 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.4; }
    25% { transform: translateY(-20px) translateX(10px); opacity: 0.7; }
    50% { transform: translateY(-40px) translateX(-5px); opacity: 0.3; }
    75% { transform: translateY(-20px) translateX(-10px); opacity: 0.6; }
  }
  
  @keyframes floatParticle1 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.3; }
    33% { transform: translateY(-30px) translateX(-15px); opacity: 0.6; }
    66% { transform: translateY(-15px) translateX(20px); opacity: 0.8; }
  }
  
  @keyframes floatParticle2 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.5; }
    20% { transform: translateY(-25px) translateX(15px); opacity: 0.3; }
    40% { transform: translateY(-50px) translateX(-10px); opacity: 0.7; }
    60% { transform: translateY(-35px) translateX(25px); opacity: 0.4; }
    80% { transform: translateY(-15px) translateX(-20px); opacity: 0.6; }
  }
  
  @keyframes floatParticle3 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.4; }
    30% { transform: translateY(-35px) translateX(-20px); opacity: 0.7; }
    70% { transform: translateY(-20px) translateX(15px); opacity: 0.5; }
  }
  
  @keyframes floatParticle4 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.6; }
    25% { transform: translateY(-40px) translateX(20px); opacity: 0.3; }
    50% { transform: translateY(-20px) translateX(-25px); opacity: 0.8; }
    75% { transform: translateY(-60px) translateX(10px); opacity: 0.4; }
  }
  
  @keyframes floatParticle5 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.3; }
    40% { transform: translateY(-45px) translateX(-15px); opacity: 0.6; }
    80% { transform: translateY(-25px) translateX(30px); opacity: 0.7; }
  }
  
  @keyframes floatParticle6 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.5; }
    35% { transform: translateY(-30px) translateX(25px); opacity: 0.4; }
    70% { transform: translateY(-55px) translateX(-20px); opacity: 0.8; }
  }
  
  @keyframes floatParticle7 {
    0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0.4; }
    50% { transform: translateY(-35px) translateX(-30px); opacity: 0.7; }
  }
  
  @keyframes waveFlow {
    0%, 100% { 
      transform: scale(1) translateY(0px);
      opacity: 0.6;
    }
    25% { 
      transform: scale(1.05) translateY(-10px);
      opacity: 0.4;
    }
    50% { 
      transform: scale(0.95) translateY(-20px);
      opacity: 0.8;
    }
    75% { 
      transform: scale(1.02) translateY(-5px);
      opacity: 0.5;
    }
  }
  
  .gradient-text {
    color: #F15840;
    font-weight: 700;
  }
`;

export default ChatInterface;
