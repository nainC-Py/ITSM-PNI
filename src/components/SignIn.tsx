import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  Alert,
  CircularProgress,
  Stack,
} from '@mui/material';
import {
  SmartToy as BotIcon,
  Security as SecurityIcon,
  Speed as SpeedIcon,
  Analytics as AnalyticsIcon,
} from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';

const SignIn: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    
    if (!email || !password) {
      setError('Please enter both email and password');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await login(email, password);
      navigate('/chat');
    } catch (err: any) {
      setError(err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const features = [
    {
      icon: <BotIcon sx={{ color: '#4285F4' }} />,
      title: 'AI-Powered Support',
      description: 'Intelligent assistance for ITSM workflows'
    },
    {
      icon: <SecurityIcon sx={{ color: '#082340' }} />,
      title: 'Secure & Reliable',
      description: 'Enterprise-grade security and compliance'
    },
    {
      icon: <SpeedIcon sx={{ color: '#34A853' }} />,
      title: 'Fast Resolution',
      description: 'Accelerate ticket resolution times'
    },
    {
      icon: <AnalyticsIcon sx={{ color: '#082340' }} />,
      title: 'Smart Analytics',
      description: 'Data-driven insights and reporting'
    }
  ];

  return (
    <Box
      sx={{
        minHeight: '100vh',
        backgroundColor: '#ffffff',
        display: 'flex',
        alignItems: 'center',
        py: 4,
        position: 'relative',
      }}
    >
      
      {/* Coforge Logo Header */}
      <Box
        sx={{
          position: 'absolute',
          top: 30,
          left: 30,
          zIndex: 2,
        }}
      >
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 0,
            padding: '10px 18px',
            backgroundColor: '#ffffff',
            borderRadius: '10px',
            border: '2px solid #082340',
            boxShadow: '0 4px 15px rgba(8, 35, 64, 0.3)',
            transition: 'all 0.3s ease',
            '&:hover': {
              transform: 'scale(1.05)',
              boxShadow: '0 6px 25px rgba(8, 35, 64, 0.5)',
            },
          }}
        >
          <Typography
            sx={{
              fontSize: '24px',
              fontWeight: 700,
              color: '#082340',
              fontFamily: '"Gotham", sans-serif',
              letterSpacing: '-0.5px',
            }}
          >
            Co
          </Typography>
            <Typography
            sx={{
              fontSize: '24px',
              fontWeight: 'bold',
              color: '#F15840',
              fontFamily: '"Gotham", sans-serif',
              letterSpacing: '-0.5px',
            }}
            >
            forge
            </Typography>
        </Box>
        <Typography
          sx={{
            fontSize: '12px',
            color: '#F15840',
            textAlign: 'center',
            mt: 1,
            fontFamily: '"Gotham", sans-serif',
            letterSpacing: '1px',
            fontWeight: 600,
            textTransform: 'uppercase',
            opacity: 0.9,
          }}
        >
          Let's Engage
        </Typography>
      </Box>

      <Container maxWidth="lg" sx={{ 
        zIndex: 1,
      }}>
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 4,
            flexDirection: { xs: 'column', md: 'row' },
          }}
        >
          {/* Left side - Branding and Features */}
          <Box sx={{ flex: 1, textAlign: { xs: 'center', md: 'left' } }}>
            <Box sx={{ mb: 3 }}>
              <Typography
                variant="h3"
                sx={{
                  fontWeight: 700,
                  mb: 1.5,
                  fontSize: { xs: '2rem', md: '2.5rem' },
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  justifyContent: { xs: 'center', md: 'flex-start' },
                  fontFamily: '"Gotham", sans-serif',
                }}
              >
                <span style={{ color: '#082340', fontFamily: '"Gotham", sans-serif' }}>ITSM</span>
                <span style={{ color: '#F15840', fontFamily: '"Gotham", sans-serif' }}>Co-Pilot</span>
              </Typography>
              <Typography
                variant="h6"
                sx={{
                  color: '#333333',
                  fontWeight: 400,
                  mb: 3,
                  fontSize: { xs: '1rem', md: '1.2rem' },
                  fontFamily: '"Gotham", sans-serif',
                }}
              >
                Revolutionize your IT Service Management with AI-powered assistance
              </Typography>
            </Box>

            <Stack spacing={2} sx={{ maxWidth: 450 }}>
              {features.map((feature, index) => (
                <Box
                  key={index}
                  sx={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 1.5,
                    p: 2,
                    borderRadius: 2,
                    backgroundColor: '#f8f9fa',
                    border: '1px solid #e9ecef',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                      backgroundColor: '#ffffff',
                      borderColor: '#082340',
                      transform: 'translateY(-2px)',
                      boxShadow: '0 8px 25px rgba(8, 35, 64, 0.2)',
                    },
                  }}
                >
                  <Box sx={{ 
                    '& svg': { fontSize: '1.8rem' },
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    width: 40,
                    height: 40,
                    borderRadius: '8px',
                    backgroundColor: 'rgba(8, 35, 64, 0.1)',
                    border: '1px solid rgba(8, 35, 64, 0.3)',
                  }}>
                    {feature.icon}
                  </Box>
                  <Box>
                    <Typography variant="body1" fontWeight={600} sx={{ color: '#082340', fontSize: '0.95rem', fontFamily: '"Gotham", sans-serif' }}>
                      {feature.title}
                    </Typography>
                    <Typography variant="body2" sx={{ color: '#555555', fontSize: '0.85rem', fontFamily: '"Gotham", sans-serif' }}>
                      {feature.description}
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Stack>
          </Box>

          {/* Right side - Enhanced Login Form */}
          <Box sx={{ flex: 1, maxWidth: 400, width: '100%' }}>
            <Paper
              elevation={0}
              sx={{
                p: 4,
                borderRadius: 3,
                backgroundColor: '#ffffff',
                border: '1px solid #e9ecef',
                backdropFilter: 'blur(10px)',
                boxShadow: '0 8px 25px rgba(0, 0, 0, 0.1)',
                position: 'relative',
                overflow: 'hidden',
                transition: 'all 0.3s ease',
                '&:hover': {
                  borderColor: '#082340',
                  transform: 'translateY(-2px)',
                  boxShadow: '0 12px 35px rgba(8, 35, 64, 0.2)',
                },
                '&::before': {
                  content: '""',
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  height: '4px',
                  background: 'linear-gradient(90deg, #082340, #0c3a63, #082340)',
                },
              }}
            >
              <Box sx={{ textAlign: 'center', mb: 3 }}>
                <Typography 
                  variant="h5" 
                  fontWeight={700} 
                  gutterBottom 
                  sx={{ 
                  color: '#082340',
                  mb: 0.5,
                  fontSize: '1.8rem',
                  fontFamily: '"Gotham", sans-serif',
                  }}
                >
                  Welcome <span style={{ color: '#F15840', fontFamily: '"Gotham", sans-serif' }}>Back !</span>
                </Typography>
                <Typography variant="body2" sx={{ color: '#555555', fontSize: '16px', fontWeight: 400, fontFamily: '"Gotham", sans-serif' }}>
                  Sign in to your account to continue
                </Typography>
              </Box>

              {error && (
                <Alert 
                  severity="error" 
                  sx={{ 
                    mb: 2,
                    backgroundColor: '#fff8f8',
                    color: '#d32f2f',
                    borderRadius: 2,
                    border: '1px solid #d32f2f',
                    fontSize: '15px',
                    '& .MuiAlert-icon': {
                      color: '#d32f2f',
                    },
                    '& .MuiAlert-message': {
                      color: '#d32f2f',
                      fontWeight: 500,
                      fontFamily: '"Gotham", sans-serif',
                    },
                  }}
                >
                  {error}
                </Alert>
              )}

              <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1 }}>
                <Box sx={{ mb: 2 }}>
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#082340', 
                      mb: 1, 
                      fontSize: '16px', 
                      fontWeight: 500,
                      pl: 0.5,
                      fontFamily: '"Gotham", sans-serif',
                    }}
                  >
                    Email Address *
                  </Typography>
                  <TextField
                    margin="none"
                    required
                    fullWidth
                    id="email"
                    name="email"
                    autoComplete="email"
                    autoFocus
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={loading}
                    size="small"
                    placeholder="Enter your email address"
                    sx={{
                      '& .MuiOutlinedInput-root': {
                        color: '#333333',
                        backgroundColor: 'rgba(0, 0, 0, 0.03)',
                        borderRadius: '10px',
                        fontSize: '16px',
                        fontFamily: '"Gotham", sans-serif',
                        '& fieldset': { 
                          borderColor: '#cccccc',
                          borderWidth: '2px',
                        },
                        '&:hover fieldset': { 
                          borderColor: '#082340',
                          borderWidth: '2px',
                        },
                        '&.Mui-focused fieldset': { 
                          borderColor: '#082340',
                          borderWidth: '2px',
                          boxShadow: '0 0 0 3px rgba(8, 35, 64, 0.1)',
                        },
                        '& input': {
                          color: '#333333',
                          fontWeight: 500,
                          fontFamily: '"Gotham", sans-serif',
                        },
                        '& input::placeholder': {
                          color: '#999999',
                          opacity: 1,
                        },
                      },
                    }}
                  />
                </Box>
                <Box sx={{ mb: 3 }}>
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#082340', 
                      mb: 1, 
                      fontSize: '16px', 
                      fontWeight: 500,
                      pl: 0.5,
                      fontFamily: '"Gotham", sans-serif',
                    }}
                  >
                    Password *
                  </Typography>
                  <TextField
                    margin="none"
                    required
                    fullWidth
                    name="password"
                    type="password"
                    id="password"
                    autoComplete="current-password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    disabled={loading}
                    size="small"
                    placeholder="Enter your password"
                    sx={{
                      '& .MuiOutlinedInput-root': {
                        color: '#333333',
                        backgroundColor: 'rgba(0, 0, 0, 0.03)',
                        borderRadius: '10px',
                        fontSize: '16px',
                        fontFamily: '"Gotham", sans-serif',
                        '& fieldset': { 
                          borderColor: '#cccccc',
                          borderWidth: '2px',
                        },
                        '&:hover fieldset': { 
                          borderColor: '#082340',
                          borderWidth: '2px',
                        },
                        '&.Mui-focused fieldset': { 
                          borderColor: '#082340',
                          borderWidth: '2px',
                          boxShadow: '0 0 0 3px rgba(8, 35, 64, 0.1)',
                        },
                        '& input': {
                          color: '#333333',
                          fontWeight: 500,
                          fontFamily: '"Gotham", sans-serif',
                        },
                        '& input::placeholder': {
                          color: '#999999',
                          opacity: 1,
                        },
                      },
                    }}
                  />
                </Box>
                <Button
                  type="submit"
                  fullWidth
                  variant="contained"
                  size="medium"
                  disabled={loading}
                  sx={{
                    py: 1.2,
                    fontSize: '14px',
                    fontWeight: 600,
                    borderRadius: '8px',
                    fontFamily: '"Gotham", sans-serif',
                    backgroundColor: '#082340',
                    color: '#FFFFFF',
                    boxShadow: '0 2px 8px rgba(8, 35, 64, 0.2)',
                    textTransform: 'none',
                    border: '1px solid transparent',
                    '&:hover': {
                      backgroundColor: '#0c3a63',
                      transform: 'translateY(-1px)',
                      boxShadow: '0 4px 12px rgba(8, 35, 64, 0.3)',
                    },
                    '&:disabled': {
                      backgroundColor: '#e0e0e0',
                      color: '#999999',
                      boxShadow: 'none',
                    },
                  }}
                >
                  {loading ? (
                    <CircularProgress size={20} color="inherit" />
                  ) : (
                    'Sign In'
                  )}
                </Button>
              </Box>
            </Paper>
          </Box>
        </Box>
      </Container>
    </Box>
  );
};

export default SignIn;

// Add CSS animations for SignIn
const signInStyles = `
  @keyframes professionalFloat {
    0%, 100% { 
      opacity: 0.6;
      transform: scale(1) rotate(0deg) translate(0, 0);
    }
    25% { 
      opacity: 0.8;
      transform: scale(1.05) rotate(90deg) translate(10px, -10px);
    }
    50% { 
      opacity: 0.4;
      transform: scale(0.95) rotate(180deg) translate(-5px, 15px);
    }
    75% { 
      opacity: 0.7;
      transform: scale(1.02) rotate(270deg) translate(15px, 5px);
    }
  }

  @keyframes professionalPulse {
    0%, 100% { 
      opacity: 0.4;
      transform: scale(1) rotate(0deg);
    }
    33% { 
      opacity: 0.6;
      transform: scale(1.1) rotate(120deg);
    }
    66% { 
      opacity: 0.3;
      transform: scale(0.9) rotate(240deg);
    }
  }

  @keyframes geometricShift {
    0% { 
      transform: translate(0, 0) rotate(0deg);
      opacity: 0.3;
    }
    25% { 
      transform: translate(30px, -30px) rotate(90deg);
      opacity: 0.1;
    }
    50% { 
      transform: translate(-15px, 20px) rotate(180deg);
      opacity: 0.2;
    }
    75% { 
      transform: translate(45px, 10px) rotate(270deg);
      opacity: 0.15;
    }
    100% { 
      transform: translate(0, 0) rotate(360deg);
      opacity: 0.3;
    }
  }

  @keyframes cardGlow {
    0%, 100% {
      box-shadow: 0 10px 30px rgba(8, 35, 64, 0.3);
    }
    50% {
      box-shadow: 0 15px 40px rgba(8, 35, 64, 0.5);
    }
  }

  @keyframes logoFloat {
    0%, 100% {
      transform: translateY(0px);
    }
    50% {
      transform: translateY(-3px);
    }
  }

  @keyframes shimmer {
    0% {
      background-position: -200% 0;
    }
    100% {
      background-position: 200% 0;
    }
  }

  @keyframes fadeInUp {
    0% {
      opacity: 0;
      transform: translateY(20px);
    }
    100% {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes slideInFromBottom {
    0% {
      opacity: 0;
      transform: translateY(30px);
    }
    100% {
      opacity: 1;
      transform: translateY(0);
    }
  }
`;

// Inject styles for SignIn
if (typeof document !== 'undefined') {
  const styleElement = document.getElementById('signin-styles') || document.createElement('style');
  styleElement.id = 'signin-styles';
  styleElement.textContent = signInStyles;
  if (!document.getElementById('signin-styles')) {
    document.head.appendChild(styleElement);
  }
}
