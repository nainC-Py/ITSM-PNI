import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Avatar,
  Chip,
  Divider,
} from '@mui/material';
import {
  Person3Rounded as PersonIcon,
  SmartToy as BotIcon,
} from '@mui/icons-material';
import { Message } from '../types';
import DataTable from './DataTable';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import rehypeSanitize from 'rehype-sanitize';

interface MessageItemProps {
  message: Message;
}

// Interface for JSON-structured content from backend
interface ContentObject {
  text?: string;
  answer?: string;
  markdown?: string;
  csv?: string;
  csv_title?: string;
  count_message?: string;
  status?: string;
  return_type?: string;
}

const MessageItem: React.FC<MessageItemProps> = ({ message }) => {
  const isUser = message.role === 'user';
  const isCSV = message.content_type === 'csv';
  const [parsedContent, setParsedContent] = useState<ContentObject | null>(null);
  
  useEffect(() => {
    // Only attempt to parse assistant messages
    if (isUser) return;
    
    if (typeof message.content !== 'string') {
      console.log("Message content is not a string:", message.content);
      return;
    }
    
    const content = message.content.trim();
    
    // First try: Check for JSON structure with key fields
    if ((content.startsWith('{') && content.endsWith('}')) || 
        content.includes('"text":') || 
        content.includes('"answer":') ||
        content.includes('"csv":')) {
      try {
        // Try standard JSON parsing
        const jsonContent = JSON.parse(content);
        console.log("Successfully parsed JSON content:", jsonContent);
        setParsedContent(jsonContent);
      } catch (error) {
        // JSON parsing failed - try with regex to extract fields from malformed JSON
        console.error("Failed to parse message content as JSON, trying fallback:", error);
        
        // Try to extract fields with regex
        try {
          const result: ContentObject = {};
          
          // Extract text field
          const textMatch = content.match(/"text"\s*:\s*"([^"]*)"|"text"\s*:\s*'([^']*)'|text\s*:\s*["']([^"']*)["']/);
          if (textMatch) {
            result.text = textMatch[1] || textMatch[2] || textMatch[3];
          }
          
          // Extract answer field
          const answerMatch = content.match(/"answer"\s*:\s*"([^"]*)"|"answer"\s*:\s*'([^']*)'|answer\s*:\s*["']([^"']*)["']/);
          if (answerMatch) {
            result.answer = answerMatch[1] || answerMatch[2] || answerMatch[3];
          }
          
          // Extract csv field
          const csvMatch = content.match(/"csv"\s*:\s*"([^"]*)"|"csv"\s*:\s*'([^']*)'|csv\s*:\s*["']([^"']*)["']/);
          if (csvMatch) {
            result.csv = csvMatch[1] || csvMatch[2] || csvMatch[3];
          }
          
          // Extract count_message field
          const countMatch = content.match(/"count_message"\s*:\s*"([^"]*)"|"count_message"\s*:\s*'([^']*)'|count_message\s*:\s*["']([^"']*)["']/);
          if (countMatch) {
            result.count_message = countMatch[1] || countMatch[2] || countMatch[3];
          }
          
          // If we extracted any fields, use them
          if (Object.keys(result).length > 0) {
            console.log("Extracted fields with regex:", result);
            setParsedContent(result);
          } else {
            // No fields extracted, treat as markdown
            console.log("No fields extracted with regex, treating as markdown");
            setParsedContent(null);
          }
        } catch (regexError) {
          console.error("Failed to extract fields with regex:", regexError);
          setParsedContent(null);
        }
      }
    } else {
      // Not a JSON structure, treat as raw markdown
      console.log("Content doesn't look like JSON, treating as markdown");
      setParsedContent(null);
    }
  }, [message.content, isUser]);

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };
  
  // For debugging - Log details about the message
  useEffect(() => {
    if (!isUser) {
      console.group(`Message ${message.id} (${formatTimestamp(message.timestamp)})`);
      console.log("Content type:", message.content_type);
      console.log("Parsed content:", parsedContent);
      
      if (parsedContent) {
        // Log what fields are available
        const fields = Object.keys(parsedContent);
        console.log("Available fields:", fields);
      }
      console.groupEnd();
    }
  }, [message, parsedContent, isUser]);

  // Define the markdownStyles for reuse
  const markdownStyles = {
    '& h1, & h2, & h3, & h4, & h5, & h6': {
      color: isUser ? '#ffffff' : '#333333',
      marginTop: '1rem',
      marginBottom: '0.5rem',
    },
    '& h1': { fontSize: '1.4rem' },
    '& h2': { fontSize: '1.3rem' },
    '& h3': { fontSize: '1.1rem' },
    '& p': { 
      marginBottom: '0.75rem',
      color: isUser ? '#f0f0f0' : '#212121',
    },
    '& ul, & ol': {
      paddingLeft: '1.5rem',
      marginBottom: '0.75rem',
    },
    '& li': {
      marginBottom: '0.25rem',
      color: isUser ? '#f0f0f0' : '#212121',
    },
    '& code': {
      backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
      padding: '0.1rem 0.3rem',
      borderRadius: '0.2rem',
    },
    '& pre': {
      backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
      padding: '0.75rem',
      borderRadius: '0.3rem',
      overflowX: 'auto',
      marginBottom: '0.75rem',
    },
    '& a': {
      color: isUser ? '#ffffff' : '#6366F1',
    }
  };

  return (
    <>
      <Box
        sx={{
          display: 'flex',
          justifyContent: isUser ? 'flex-end' : 'flex-start',
          mb: 1.5, // Reduced margin bottom
          maxWidth: '100%',
        }}
      >
        <Box
          sx={{
            display: 'flex',
            flexDirection: isUser ? 'row-reverse' : 'row',
            alignItems: 'flex-start',
            gap: 0.75, // Reduced gap
            maxWidth: '85%', // Slightly wider messages
          }}
        >
          {/* Avatar */}
          <Avatar
            sx={{
              bgcolor: isUser ? '#6366F1' : '#F5F5F5',
              width: 28, // Smaller avatar
              height: 28, // Smaller avatar
              color: isUser ? '#FFFFFF' : '#212121',
              border: isUser ? 'none' : '1px solid #E0E0E0',
            }}
          >
            {isUser ? <PersonIcon sx={{ fontSize: '1rem' }} /> : <BotIcon sx={{ fontSize: '1rem', color: '#212121' }} />}
          </Avatar>

          {/* Message Content */}
          <Paper
            elevation={isUser ? 1 : 2}
            sx={{
              p: 1.5, // Reduced padding
              background: isUser 
                ? 'linear-gradient(135deg, #6366F1 0%, #3B82F6 100%)' // Gradient for user messages
                : '#FFFFFF', // White for assistant messages
              color: isUser ? '#ffffff' : '#212121', // White text for user, dark gray for assistant
              borderRadius: 2, // More rounded corners
              wordBreak: 'break-word',
              border: isUser ? 'none' : '1px solid #E0E0E0', // Subtle border for assistant messages
              boxShadow: isUser 
                ? 'none' 
                : '0 2px 4px rgba(0, 0, 0, 0.05)', // Light shadow for assistant messages
            }}
          >
            {/* Message Header */}
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                mb: 0.5, // Reduced bottom margin
              }}
            >
              <Typography
                variant="caption"
                sx={{
                  fontWeight: 'bold',
                  color: isUser ? '#ffffff' : '#212121', // Adjusted color based on sender
                  fontSize: '0.7rem', // Smaller font size
                }}
              >
                {isUser ? 'You' : 'Assistant'}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
                {isCSV && !parsedContent?.csv && (
                  <Chip
                    label="CSV"
                    size="small"
                    color="info"
                    variant="outlined"
                    sx={{ 
                      height: 18, 
                      fontSize: '0.65rem',
                      borderColor: isUser ? '#FFFFFF' : '#6366F1',
                      color: isUser ? '#FFFFFF' : '#6366F1', 
                    }} // Smaller chip
                  />
                )}
                <Typography
                  variant="caption"
                  sx={{
                    color: isUser ? 'rgba(255,255,255,0.7)' : 'rgba(0,0,0,0.6)', // Adjusted opacity based on sender
                    fontSize: '0.7rem', // Smaller font size
                  }}
                >
                  {formatTimestamp(message.timestamp)}
                </Typography>
              </Box>
            </Box>

            {/* Message Content */}
            {isUser ? (
              // USER MESSAGE CONTENT
              <Typography
                variant="body2"
                sx={{
                  whiteSpace: 'pre-wrap',
                  color: '#ffffff',
                  fontSize: '0.85rem',
                  lineHeight: 1.4,
                }}
              >
                {message.content}
              </Typography>
            ) : isCSV ? (
              // STANDALONE CSV CONTENT (when content_type is 'csv')
              <Box>
                <Typography
                  variant="body2"
                  sx={{
                    color: '#212121',
                    fontSize: '0.85rem',
                    marginBottom: '1rem',
                  }}
                >
                  Here's the data you requested:
                </Typography>
                <Box sx={{ mt: 2 }}>
                  <DataTable 
                    data={message.content} 
                    title="CSV Data"
                  />
                </Box>
              </Box>
            ) : parsedContent ? (
              // JSON STRUCTURED CONTENT
              <Box>
                {/* TEXT/ANSWER CONTENT - Prefer answer field over text */}
                {(parsedContent.answer || parsedContent.text) && (
                  <Box sx={{ 
                    mb: parsedContent.count_message ? 1 : 2,
                    '& h1, & h2, & h3, & h4, & h5, & h6': {
                      color: isUser ? '#ffffff' : '#333333',
                      marginTop: '1rem',
                      marginBottom: '0.5rem',
                    },
                    '& h1': { fontSize: '1.4rem' },
                    '& h2': { fontSize: '1.3rem' },
                    '& h3': { fontSize: '1.1rem' },
                    '& p': { 
                      marginBottom: '0.75rem',
                      color: isUser ? '#f0f0f0' : '#212121',
                    },
                    '& ul, & ol': {
                      paddingLeft: '1.5rem',
                      marginBottom: '0.75rem',
                    },
                    '& li': {
                      marginBottom: '0.25rem',
                      color: isUser ? '#f0f0f0' : '#212121',
                    },
                    '& code': {
                      backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
                      padding: '0.1rem 0.3rem',
                      borderRadius: '0.2rem',
                    },
                    '& pre': {
                      backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
                      padding: '0.75rem',
                      borderRadius: '0.3rem',
                      overflowX: 'auto',
                      marginBottom: '0.75rem',
                    },
                    '& a': {
                      color: isUser ? '#ffffff' : '#6366F1',
                    }
                  }}>
                    <ReactMarkdown 
                      remarkPlugins={[remarkGfm]} 
                      rehypePlugins={[rehypeRaw, rehypeSanitize]}
                    >
                      {parsedContent.answer || parsedContent.text || ''}
                    </ReactMarkdown>
                  </Box>
                )}
                
                {/* COUNT MESSAGE - With divider */}
                {parsedContent.count_message && (
                  <Box sx={{ mt: 2, mb: parsedContent.csv ? 2 : 0 }}>
                    <Divider sx={{ mb: 1.5, borderColor: isUser ? 'rgba(255, 255, 255, 0.2)' : 'rgba(0, 0, 0, 0.1)' }} />
                    <Typography 
                      variant="body2"
                      sx={{
                        color: isUser ? '#f0f0f0' : '#212121',
                        fontSize: '0.85rem',
                        fontWeight: 'medium',
                        backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
                        p: 1,
                        borderRadius: '0.3rem',
                      }}
                    >
                      {parsedContent.count_message}
                    </Typography>
                  </Box>
                )}
              </Box>
            ) : (
              // DEFAULT MARKDOWN CONTENT (not JSON or CSV)
              <Box 
                sx={{ 
                  '& h1, & h2, & h3, & h4, & h5, & h6': {
                    color: isUser ? '#ffffff' : '#333333',
                    marginTop: '1rem',
                    marginBottom: '0.5rem',
                  },
                  '& h1': { fontSize: '1.4rem' },
                  '& h2': { fontSize: '1.3rem' },
                  '& h3': { fontSize: '1.1rem' },
                  '& p': { 
                    marginBottom: '0.75rem',
                    color: isUser ? '#f0f0f0' : '#212121',
                  },
                  '& ul, & ol': {
                    paddingLeft: '1.5rem',
                    marginBottom: '0.75rem',
                  },
                  '& li': {
                    marginBottom: '0.25rem',
                    color: isUser ? '#f0f0f0' : '#212121',
                  },
                  '& code': {
                    backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
                    padding: '0.1rem 0.3rem',
                    borderRadius: '0.2rem',
                  },
                  '& pre': {
                    backgroundColor: isUser ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
                    padding: '0.75rem',
                    borderRadius: '0.3rem',
                    overflowX: 'auto',
                    marginBottom: '0.75rem',
                  },
                  '& a': {
                    color: isUser ? '#ffffff' : '#6366F1',
                  }
                }}
              >
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  rehypePlugins={[rehypeRaw, rehypeSanitize]}
                >
                  {message.content}
                </ReactMarkdown>
              </Box>
            )}
          </Paper>

          {/* CSV Data Table - For standalone CSV data not in JSON */}
          {isCSV && message.csv_data && message.csv_data.length > 0 && (
            <DataTable
              data={message.csv_data}
              title={`Data from ${formatTimestamp(message.timestamp)}`}
            />
          )}
        </Box>
      </Box>
      
      {/* Render CSV data in separate message if it exists in parsedContent */}
      {!isUser && parsedContent && parsedContent.csv && (
        <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-start', mb: 1.5, maxWidth: '100%' }}>
          <Box sx={{ display: 'flex', flexDirection: 'row', alignItems: 'flex-start', gap: 0.75, maxWidth: '85%' }}>
            <Avatar sx={{ bgcolor: '#F5F5F5', width: 28, height: 28, border: '1px solid #E0E0E0' }}>
              <BotIcon sx={{ fontSize: '1rem', color: '#212121' }} />
            </Avatar>
            <Box sx={{ minWidth: 0, flex: 1 }}>
              <Paper elevation={2} sx={{ 
                p: 0.5, 
                bgcolor: '#FFFFFF', 
                color: '#212121', 
                borderRadius: 2, 
                border: '1px solid #E0E0E0',
                boxShadow: '0 2px 4px rgba(0, 0, 0, 0.05)',
                wordBreak: 'break-word' 
              }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5, px: 1, pt: 0.75 }}>
                  <Typography variant="caption" sx={{ fontWeight: 'bold', color: '#212121', fontSize: '0.7rem' }}>
                    Data Table
                  </Typography>
                  <Chip label="CSV" size="small" color="info" variant="outlined" sx={{ height: 18, fontSize: '0.65rem', borderColor: '#6366F1', color: '#6366F1' }} />
                  <Typography variant="caption" sx={{ color: 'rgba(0,0,0,0.6)', fontSize: '0.7rem' }}>
                    {formatTimestamp(message.timestamp)}
                  </Typography>
                </Box>
                <Box sx={{ mt: 0.5 }}>
                  <DataTable 
                    data={parsedContent.csv as string} 
                    title={parsedContent.csv_title || "Incident Data"} 
                  />
                </Box>
              </Paper>
            </Box>
          </Box>
        </Box>
      )}
    </>
  );
};

export default MessageItem;
