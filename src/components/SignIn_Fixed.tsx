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
      icon: <BotIcon sx={{ color: '#F15840' }} />,
      title: 'AI-Powered Support',
      description: 'Intelligent assistance for ITSM workflows'
    },
    {
      icon: <SecurityIcon sx={{ color: '#F15840' }} />,
      title: 'Secure & Reliable',
      description: 'Enterprise-grade security and compliance'
    },
    {
      icon: <SpeedIcon sx={{ color: '#FFFFFF' }} />,
      title: 'Fast Resolution',
      description: 'Accelerate ticket resolution times'
    },
    {
      icon: <AnalyticsIcon sx={{ color: '#FFFFFF' }} />,
      title: 'Smart Analytics',
      description: 'Data-driven insights and reporting'
    }
  ];

  return (
    <Box
      sx={{
        minHeight: '100vh',
        backgroundColor: '#1a1a1a',
        display: 'flex',
        alignItems: 'center',
        py: 4,
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Coforge Background Animation */}
      <Box
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: `
            radial-gradient(circle at 20% 80%, rgba(241, 88, 64, 0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(241, 88, 64, 0.08) 0%, transparent 50%),
            radial-gradient(circle at 40% 40%, rgba(255, 255, 255, 0.03) 0%, transparent 50%)
          `,
          animation: 'floatGradients 20s ease-in-out infinite',
          zIndex: 0,
        }}
      />
      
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
            gap: 0.8,
            padding: '12px 20px',
            backgroundColor: '#2a2a2a',
            borderRadius: '12px',
            border: '2px solid #F15840',
            boxShadow: '0 4px 20px rgba(241, 88, 64, 0.2)',
          }}
        >
          <Typography
            sx={{
              fontSize: '28px',
              fontWeight: 700,
              color: '#FFFFFF',
              fontFamily: '"Arial", sans-serif',
              letterSpacing: '-0.5px',
            }}
          >
            Co
          </Typography>
          <Typography
            sx={{
              fontSize: '28px',
              fontWeight: 700,
              color: '#F15840',
              fontFamily: '"Arial", sans-serif',
              letterSpacing: '-0.5px',
            }}
          >
            forge
          </Typography>
        </Box>
        <Typography
          sx={{
            fontSize: '10px',
            color: '#FFFFFF',
            textAlign: 'center',
            mt: 1,
            fontFamily: '"Arial", sans-serif',
            letterSpacing: '0.8px',
            fontWeight: 500,
          }}
        >
          Scale. Innovate. Differentiate.
        </Typography>
      </Box>

      <Container maxWidth="lg" sx={{ zIndex: 1 }}>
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
            <Box sx={{ mb: 4 }}>
              <Typography
                variant="h2"
                sx={{
                  fontWeight: 700,
                  mb: 2,
                  color: '#F15840',
                  textShadow: '0 2px 4px rgba(0,0,0,0.3)',
                }}
              >
                ITSM Co-Pilot
              </Typography>
              <Typography
                variant="h5"
                sx={{
                  color: '#FFFFFF',
                  fontWeight: 400,
                  mb: 4,
                  textShadow: '0 1px 2px rgba(0,0,0,0.5)',
                }}
              >
                Revolutionize your IT Service Management with AI-powered assistance
              </Typography>
            </Box>

            <Stack spacing={3} sx={{ maxWidth: 500 }}>
              {features.map((feature, index) => (
                <Box
                  key={index}
                  sx={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 2,
                    p: 2,
                    borderRadius: 2,
                    backgroundColor: '#2a2a2a',
                    border: '1px solid #404040',
                    transition: 'all 0.3s ease',
                    '&:hover': {
                      backgroundColor: '#333333',
                      borderColor: '#F15840',
                      transform: 'translateY(-2px)',
                      boxShadow: '0 4px 20px rgba(241, 88, 64, 0.2)',
                    },
                  }}
                >
                  {feature.icon}
                  <Box>
                    <Typography variant="subtitle1" fontWeight={600} sx={{ color: '#ffffff' }}>
                      {feature.title}
                    </Typography>
                    <Typography variant="body2" sx={{ color: '#b3b3b3' }}>
                      {feature.description}
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Stack>
          </Box>

          {/* Right side - Enhanced Login Form */}
          <Box sx={{ flex: 1, maxWidth: 450, width: '100%' }}>
            <Paper
              elevation={0}
              sx={{
                p: 5,
                borderRadius: 4,
                backgroundColor: 'rgba(42, 42, 42, 0.95)',
                border: '1px solid #404040',
                backdropFilter: 'blur(10px)',
                boxShadow: '0 20px 40px rgba(0, 0, 0, 0.3)',
                position: 'relative',
                overflow: 'hidden',
                '&::before': {
                  content: '""',
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  height: '4px',
                  background: '#F15840',
                },
              }}
            >
              <Box sx={{ textAlign: 'center', mb: 5 }}>
                <Typography 
                  variant="h4" 
                  fontWeight={700} 
                  gutterBottom 
                  sx={{ 
                    color: '#F15840',
                    mb: 1,
                    textShadow: '0 2px 4px rgba(0,0,0,0.3)',
                  }}
                >
                  Welcome Back
                </Typography>
                <Typography variant="body1" sx={{ color: '#FFFFFF', fontSize: '16px', fontWeight: 500 }}>
                  Sign in to your account to continue
                </Typography>
              </Box>

              {error && (
                <Alert 
                  severity="error" 
                  sx={{ 
                    mb: 3,
                    backgroundColor: '#2a2a2a',
                    color: '#ffffff',
                    borderRadius: 2,
                    border: '1px solid #ef4444',
                    '& .MuiAlert-icon': {
                      color: '#ef4444',
                    },
                  }}
                >
                  {error}
                </Alert>
              )}

              <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1 }}>
                <TextField
                  margin="normal"
                  required
                  fullWidth
                  id="email"
                  label="Email Address"
                  name="email"
                  autoComplete="email"
                  autoFocus
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  disabled={loading}
                  sx={{
                    mb: 3,
                    '& .MuiInputLabel-root': { 
                      color: '#FFFFFF',
                      fontSize: '16px',
                      fontWeight: 500,
                      '&.Mui-focused': { color: '#F15840' },
                    },
                    '& .MuiOutlinedInput-root': {
                      color: '#FFFFFF',
                      backgroundColor: 'rgba(255, 255, 255, 0.05)',
                      borderRadius: '12px',
                      fontSize: '16px',
                      '& fieldset': { 
                        borderColor: '#666666',
                        borderWidth: '2px',
                      },
                      '&:hover fieldset': { 
                        borderColor: '#F15840',
                        borderWidth: '2px',
                      },
                      '&.Mui-focused fieldset': { 
                        borderColor: '#F15840',
                        borderWidth: '2px',
                        boxShadow: '0 0 0 3px rgba(241, 88, 64, 0.1)',
                      },
                    },
                  }}
                />
                <TextField
                  margin="normal"
                  required
                  fullWidth
                  name="password"
                  label="Password"
                  type="password"
                  id="password"
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  disabled={loading}
                  sx={{
                    mb: 4,
                    '& .MuiInputLabel-root': { 
                      color: '#FFFFFF',
                      fontSize: '16px',
                      fontWeight: 500,
                      '&.Mui-focused': { color: '#F15840' },
                    },
                    '& .MuiOutlinedInput-root': {
                      color: '#FFFFFF',
                      backgroundColor: 'rgba(255, 255, 255, 0.05)',
                      borderRadius: '12px',
                      fontSize: '16px',
                      '& fieldset': { 
                        borderColor: '#666666',
                        borderWidth: '2px',
                      },
                      '&:hover fieldset': { 
                        borderColor: '#F15840',
                        borderWidth: '2px',
                      },
                      '&.Mui-focused fieldset': { 
                        borderColor: '#F15840',
                        borderWidth: '2px',
                        boxShadow: '0 0 0 3px rgba(241, 88, 64, 0.1)',
                      },
                    },
                  }}
                />
                <Button
                  type="submit"
                  fullWidth
                  variant="contained"
                  size="large"
                  disabled={loading}
                  sx={{
                    py: 2,
                    fontSize: '16px',
                    fontWeight: 700,
                    borderRadius: '12px',
                    backgroundColor: '#F15840',
                    color: '#FFFFFF',
                    boxShadow: '0 8px 20px rgba(241, 88, 64, 0.3)',
                    textTransform: 'none',
                    '&:hover': {
                      backgroundColor: '#D14535',
                      transform: 'translateY(-2px)',
                      boxShadow: '0 12px 30px rgba(241, 88, 64, 0.4)',
                    },
                    '&:disabled': {
                      backgroundColor: '#404040',
                      color: '#b3b3b3',
                    },
                  }}
                >
                  {loading ? (
                    <CircularProgress size={24} color="inherit" />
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
  @keyframes floatGradients {
    0%, 100% { 
      opacity: 0.6;
      transform: scale(1) rotate(0deg);
    }
    25% { 
      opacity: 0.8;
      transform: scale(1.05) rotate(90deg);
    }
    50% { 
      opacity: 0.4;
      transform: scale(0.95) rotate(180deg);
    }
    75% { 
      opacity: 0.7;
      transform: scale(1.02) rotate(270deg);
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
