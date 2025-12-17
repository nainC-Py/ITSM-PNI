import React, { useState } from 'react';
import { Box, IconButton } from '@mui/material';
import { Menu as MenuIcon, Close as CloseIcon } from '@mui/icons-material';
import ChatSidebar from './ChatSidebar';
import ChatInterface from './ChatInterface';
import { ChatProvider } from '../contexts/ChatContext';

const SIDEBAR_WIDTH = 320;

const ChatPage: React.FC = () => {
  const [sidebarVisible, setSidebarVisible] = useState(true);

  const toggleSidebar = () => {
    setSidebarVisible(!sidebarVisible);
  };

  return (
    <ChatProvider>
      <Box sx={{ display: 'flex', height: '100vh', overflow: 'hidden', position: 'relative' }}>
        {/* Sidebar Toggle Button */}
        <IconButton
          onClick={toggleSidebar}
          sx={{
            position: 'fixed',
            top: 16,
            left: sidebarVisible ? SIDEBAR_WIDTH + 8 : 16,
            zIndex: 1200,
            backgroundColor: '#ffffff',
            color: '#F15840',
            border: '1px solid #F15840',
            borderRadius: '8px',
            width: '40px',
            height: '40px',
            boxShadow: '0 4px 12px rgba(241, 88, 64, 0.3)',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            '&:hover': {
              backgroundColor: '#f8f9fa',
              transform: 'scale(1.05)',
              boxShadow: '0 6px 16px rgba(241, 88, 64, 0.4)',
            },
            '&:active': {
              transform: 'scale(0.95)',
            },
          }}
        >
          {sidebarVisible ? <CloseIcon /> : <MenuIcon />}
        </IconButton>

        {/* Sidebar with slide animation */}
        <Box
          sx={{
            width: sidebarVisible ? SIDEBAR_WIDTH : 0,
            overflow: 'hidden',
            transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            position: 'relative',
          }}
        >
          <ChatSidebar width={SIDEBAR_WIDTH} visible={sidebarVisible} />
        </Box>
        
        {/* Main chat interface */}
        <Box
          sx={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            minWidth: 0,
            transition: 'margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          }}
        >
          <ChatInterface />
        </Box>
      </Box>
    </ChatProvider>
  );
};

export default ChatPage;
