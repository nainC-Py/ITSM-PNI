import React, { useState, useMemo } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  TableSortLabel,
} from '@mui/material';
import {
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Typography,
  MenuItem,
  FormControl,
  InputLabel,
  Select,
  Paper,
  Chip,
  IconButton,
  TextField,
} from '@mui/material';
import {
  Download as DownloadIcon,
  BarChart as ChartIcon,
  FilterAlt as FilterIcon,
  Clear as ClearIcon,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import Papa from 'papaparse';

interface DataTableProps {
  data: any[] | string;
  title?: string;
}

// Chart type options
type ChartType = 'bar' | 'line' | 'pie' | 'area';

// Sort direction type
type Order = 'asc' | 'desc';

// Filter operator type
type FilterOperator = 'contains' | 'equals' | 'startsWith' | 'endsWith' | 'greaterThan' | 'lessThan';

interface Filter {
  id: string;
  value: string;
  operator: FilterOperator;
}

const DataTable: React.FC<DataTableProps> = ({ data, title = 'Data Table' }) => {
  const [chartDialogOpen, setChartDialogOpen] = useState(false);
  const [chartColumn, setChartColumn] = useState<string>('');
  const [chartType, setChartType] = useState<ChartType>('bar');
  const [activeFilters, setActiveFilters] = useState<Filter[]>([]);
  const [orderBy, setOrderBy] = useState<string>('');
  const [order, setOrder] = useState<Order>('asc');
  const [filterDialogOpen, setFilterDialogOpen] = useState(false);
  const [tempFilter, setTempFilter] = useState<Filter | null>(null);
  // Track expanded cell with row and column indices
  const [expandedCell, setExpandedCell] = useState<{rowIndex: number, columnId: string} | null>(null);
  
  // Parse CSV string to array if data is a string
  const parsedData = useMemo(() => {
    if (typeof data === 'string') {
      try {
        const result = Papa.parse(data, { header: true });
        // Filter out any rows that are completely empty or have undefined values for all columns
        return (result.data as any[]).filter(row => {
          // Check if this is an empty row (all properties are empty or undefined)
          const hasValues = Object.values(row).some(value => 
            value !== undefined && value !== null && value !== ''
          );
          return hasValues;
        });
      } catch (error) {
        console.error("Failed to parse CSV string:", error);
        return [];
      }
    }
    // Filter out any undefined or empty rows from array data too
    return Array.isArray(data) 
      ? data.filter(row => {
          if (!row) return false;
          return Object.values(row).some(value => 
            value !== undefined && value !== null && value !== ''
          );
        })
      : [];
  }, [data]);
  
  // Generate columns from data
  const columns = useMemo(() => {
    if (!parsedData || parsedData.length === 0) return [];
    
    const sampleRow = parsedData[0];
    return Object.keys(sampleRow).map((key) => ({
      id: key,
      label: key,
      minWidth: 150,
      format: (value: any) => {
        // Format dates if detected
        if (value && typeof value === 'string' && /^\d{4}-\d{2}-\d{2}/.test(value)) {
          try {
            const date = new Date(value);
            if (!isNaN(date.getTime())) {
              return date.toLocaleDateString();
            }
          } catch (e) {
            // Not a valid date, continue with default rendering
          }
        }
        
        // Format numbers with commas
        if (typeof value === 'number') {
          return value.toLocaleString();
        }
        
        // URLs as clickable links
        if (typeof value === 'string' && (value.startsWith('http://') || value.startsWith('https://'))) {
          return (
            <a 
              href={value} 
              target="_blank" 
              rel="noopener noreferrer" 
              onClick={(e) => e.stopPropagation()}
            >
              {value}
            </a>
          );
        }
        
        // For JSON objects, pretty print them
        if (typeof value === 'object' && value !== null) {
          try {
            return JSON.stringify(value, null, 2);
          } catch (e) {
            // If JSON stringification fails, fallback to default
          }
        }
        
        return String(value);
      },
    }));
  }, [parsedData]);
  
  // Add pagination state
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  
  const handleChangePage = (_event: unknown, newPage: number) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event: React.ChangeEvent<HTMLInputElement>) => {
    setRowsPerPage(+event.target.value);
    setPage(0);
  };
  
  // Sort functions
  const handleRequestSort = (property: string) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  // Apply sorting to data
  const sortedData = useMemo(() => {
    if (!orderBy) return parsedData;
    
    return [...parsedData].sort((a, b) => {
      const aValue = a[orderBy];
      const bValue = b[orderBy];
      
      // Handle different types of data for sorting
      if (typeof aValue === 'number' && typeof bValue === 'number') {
        return order === 'asc' ? aValue - bValue : bValue - aValue;
      }
      
      // Convert to string for consistent comparison
      const aString = String(aValue || '').toLowerCase();
      const bString = String(bValue || '').toLowerCase();
      
      return order === 'asc' 
        ? aString.localeCompare(bString) 
        : bString.localeCompare(aString);
    });
  }, [parsedData, order, orderBy]);
  
  // Filter functions
  const handleAddFilter = (filter: Filter) => {
    setActiveFilters(prev => [...prev, filter]);
    setFilterDialogOpen(false);
    setTempFilter(null);
  };
  
  // Update existing filter
  const handleUpdateFilter = (filter: Filter) => {
    setActiveFilters(prev => 
      prev.map(f => f.id === filter.id && f.operator === filter.operator ? filter : f)
    );
  };

  // Clear filter
  const clearFilter = (filterId: string, operator: FilterOperator) => {
    setActiveFilters(prev => prev.filter(f => !(f.id === filterId && f.operator === operator)));
  };
  
  // Get unique values from a specific column for filter suggestions
  const getUniqueColumnValues = (columnId: string, limit = 20) => {
    if (!parsedData || parsedData.length === 0) return [];
    
    // Get unique values and sort them for display
    const valueMap = new Map<string, number>();
    parsedData.forEach(row => {
      const value = String(row[columnId] || '').trim();
      if (value) {
        valueMap.set(value, (valueMap.get(value) || 0) + 1);
      }
    });
    
    // Convert to array and sort by frequency (most common first)
    return Array.from(valueMap.entries())
      .sort((a, b) => b[1] - a[1])
      .slice(0, limit)
      .map(([value, count]) => ({ value, count }));
  };

  // Clear all filters
  const clearAllFilters = () => {
    setActiveFilters([]);
  };
  
  // Function to apply filters
  const filteredData = useMemo(() => {
    if (activeFilters.length === 0) return sortedData;
    
    return sortedData.filter(row => 
      activeFilters.every(filter => {
        const value = row[filter.id];
        const filterValue = filter.value.toLowerCase();
        const stringValue = String(value || '').toLowerCase();
        
        switch (filter.operator) {
          case 'contains':
            return stringValue.includes(filterValue);
          case 'equals':
            return stringValue === filterValue;
          case 'startsWith':
            return stringValue.startsWith(filterValue);
          case 'endsWith':
            return stringValue.endsWith(filterValue);
          case 'greaterThan':
            return Number(value) > Number(filterValue);
          case 'lessThan':
            return Number(value) < Number(filterValue);
          default:
            return true;
        }
      })
    );
  }, [sortedData, activeFilters]);
  
  // Export to CSV
  const handleExportData = () => {
    const csvContent = typeof data === 'string' 
      ? data 
      : Papa.unparse(parsedData);
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `${title.replace(/\s+/g, '_')}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Generate chart data
  const generateChartData = () => {
    if (!chartColumn) return [];

    // For numerical data, use a different aggregation strategy
    const isNumeric = parsedData.some(row => 
      !isNaN(parseFloat(row[chartColumn])) && isFinite(row[chartColumn])
    );

    if (isNumeric) {
      // For numeric data, show all points without aggregation
      return parsedData.map((row, index) => ({
        index: index + 1, // Use index as x-axis if showing all points
        name: row[Object.keys(row)[0]] || `Item ${index + 1}`, // Use first column as name if available
        value: parseFloat(row[chartColumn]) || 0
      }));
    } else {
      // For categorical data, aggregate by count
      return parsedData.reduce((acc: any[], row) => {
        const value = String(row[chartColumn] || '');
        if (!value) return acc; // Skip empty values
        
        const existing = acc.find(item => item.name === value);
        if (existing) {
          existing.value += 1;
        } else {
          acc.push({ name: value, value: 1 });
        }
        return acc;
      }, []).sort((a: any, b: any) => b.value - a.value); // Sort by frequency
    }
  };

  // Render different chart types
  const renderChart = () => {
    const chartData = generateChartData();
    if (chartData.length === 0) return null;

    // Limit data points to avoid overcrowding
    const displayData = chartData.slice(0, 20);
    
    // COLORS array for pie chart
    const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d', '#ffc658', '#8dd1e1'];
    
    switch (chartType) {
      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={displayData} margin={{ top: 20, right: 30, left: 20, bottom: 70 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={70} />
              <YAxis />
              <Tooltip formatter={(value) => [value, chartColumn]} />
              <Legend />
              <Bar dataKey="value" name={chartColumn} fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        );
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={displayData} margin={{ top: 20, right: 30, left: 20, bottom: 70 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={70} />
              <YAxis />
              <Tooltip formatter={(value) => [value, chartColumn]} />
              <Legend />
              <Line type="monotone" dataKey="value" name={chartColumn} stroke="#8884d8" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 8 }} />
            </LineChart>
          </ResponsiveContainer>
        );
      case 'area':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <AreaChart data={displayData} margin={{ top: 20, right: 30, left: 20, bottom: 70 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={70} />
              <YAxis />
              <Tooltip formatter={(value) => [value, chartColumn]} />
              <Legend />
              <Area type="monotone" dataKey="value" name={chartColumn} stroke="#8884d8" fill="#8884d8" fillOpacity={0.3} />
            </AreaChart>
          </ResponsiveContainer>
        );
      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <PieChart>
              <Pie
                data={displayData}
                cx="50%"
                cy="50%"
                labelLine={true}
                outerRadius={150}
                fill="#8884d8"
                dataKey="value"
                nameKey="name"
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              >
                {displayData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => [value, chartColumn]} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        );
      default:
        return null;
    }
  };

  // Helper function to get operator symbol for display
  const getOperatorSymbol = (operator: FilterOperator): string => {
    switch (operator) {
      case 'contains': return 'contains';
      case 'equals': return '=';
      case 'startsWith': return 'starts with';
      case 'endsWith': return 'ends with';
      case 'greaterThan': return '>';
      case 'lessThan': return '<';
      default: return '=';
    }
  };

  // Material React Table v2 configuration

  if (!parsedData || parsedData.length === 0) {
    return (
      <Box sx={{ p: 2, textAlign: 'center' }}>
        <Typography color="textSecondary">No data to display</Typography>
      </Box>
    );
  }

  return (
    <Paper sx={{ 
      p: 2, 
      borderRadius: 2, 
      boxShadow: 1,
      bgcolor: '#FFFFFF', // Light background
      color: '#212121', // Dark text
      border: '1px solid #E0E0E0' // Subtle border
    }}>
      <Box sx={{ mb: 2 }}>
        <Typography variant="h5" sx={{ mb: 1, color: '#212121', fontWeight: 600 }}>{title}</Typography>
      </Box>
      
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 2, alignItems: 'center', justifyContent: 'space-between' }}>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center' }}>
          {activeFilters.length > 0 && (
            <>
              <Typography variant="body2" sx={{ mr: 1, color: '#a3a3b5' }}>Active filters:</Typography>
              {activeFilters.map((filter, index) => (
                <Chip
                  key={`${filter.id}-${filter.operator}-${index}`}
                  label={`${filter.id} ${getOperatorSymbol(filter.operator)} ${filter.value}`}
                  onDelete={() => clearFilter(filter.id, filter.operator)}
                  size="small"
                  color="primary"
                  sx={{ 
                    borderRadius: '4px',
                    backgroundColor: '#F5F5F5', // Light chip background
                    color: '#212121',
                    border: '1px solid #E0E0E0', // Subtle border
                    '& .MuiChip-label': { fontWeight: 500 }
                  }}
                />
              ))}
              <IconButton 
                size="small" 
                onClick={clearAllFilters}
                sx={{ ml: 1, color: '#6366F1' }}
              >
                <ClearIcon fontSize="small" />
              </IconButton>
            </>
          )}
        </Box>
        <Button
          variant="contained"
          startIcon={<FilterIcon />}
          onClick={() => setFilterDialogOpen(true)}
          size="small"
          sx={{ height: 32, bgcolor: '#6366F1', '&:hover': { bgcolor: '#4F46E5' } }}
        >
          Add Filter
        </Button>
      </Box>
      
      <Box sx={{ width: '100%', overflow: 'hidden' }}>
        <TableContainer sx={{ maxHeight: 600, overflow: 'auto' }}>
          <Table stickyHeader aria-label="sticky table">
            <TableHead>
              <TableRow>
                {columns.map((column) => (
                  <TableCell
                    key={column.id}
                    style={{ 
                      minWidth: column.minWidth, 
                      backgroundColor: '#F5F5F5', // Light gray header background
                      color: '#212121',
                      fontWeight: 'bold',
                      whiteSpace: 'nowrap',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis'
                    }}
                    sortDirection={orderBy === column.id ? order : false}
                  >
                    <TableSortLabel
                      active={orderBy === column.id}
                      direction={orderBy === column.id ? order : 'asc'}
                      onClick={() => handleRequestSort(column.id)}
                      sx={{ 
                        fontWeight: 'bold',
                        color: '#212121', 
                        '&.MuiTableSortLabel-active': {
                          color: '#6366F1'
                        },
                        '& .MuiTableSortLabel-icon': {
                          color: '#6366F1 !important'
                        }
                      }}
                    >
                      {column.label}
                    </TableSortLabel>
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredData
                .slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)
                .map((row, index) => {
                  return (
                    <TableRow 
                      hover 
                      role="checkbox" 
                      tabIndex={-1} 
                      key={index}
                      sx={{ 
                        '&:nth-of-type(odd)': { bgcolor: '#FFFFFF' }, // Striped rows
                        '&:nth-of-type(even)': { bgcolor: '#FAFAFA' },
                        '&:hover': { bgcolor: '#F5F5F5 !important' },
                      }}
                    >
                      {columns.map((column) => {
                        const value = row[column.id];
                        const stringValue = String(value || '');
                        const isLongContent = stringValue.length > 100;
                        const isExpanded = expandedCell?.rowIndex === index && expandedCell?.columnId === column.id;
                        
                        return (
                          <TableCell 
                            key={column.id}
                            sx={{ 
                              color: '#212121',
                              borderBottom: '1px solid #E0E0E0',
                              maxWidth: isExpanded ? 'none' : (isLongContent ? '300px' : 'none'),
                              cursor: isLongContent ? 'pointer' : 'default',
                              position: 'relative',
                              whiteSpace: isExpanded ? 'normal' : 'nowrap',
                              overflow: isExpanded ? 'visible' : 'hidden',
                              textOverflow: isExpanded ? 'clip' : 'ellipsis',
                              padding: isLongContent && isExpanded ? '16px' : '8px 16px',
                              '&:hover': isLongContent ? {
                                backgroundColor: '#F5F5F5',
                              } : {}
                            }}
                            onClick={() => {
                              if (isLongContent) {
                                if (isExpanded) {
                                  setExpandedCell(null);
                                } else {
                                  setExpandedCell({ rowIndex: index, columnId: column.id });
                                }
                              }
                            }}
                            title={isLongContent && !isExpanded ? "Click to expand" : ""}
                          >
                            {isExpanded && isLongContent && (
                              <IconButton 
                                size="small" 
                                onClick={(e) => {
                                  e.stopPropagation();
                                  setExpandedCell(null);
                                }}
                                sx={{
                                  position: 'absolute',
                                  right: 4,
                                  top: 4,
                                  color: '#616161',
                                  bgcolor: 'rgba(255,255,255,0.8)',
                                  '&:hover': {
                                    bgcolor: 'rgba(245,245,245,0.9)',
                                  }
                                }}
                              >
                                <ClearIcon fontSize="small" />
                              </IconButton>
                            )}
                            <Box sx={{
                              maxHeight: isExpanded ? 'none' : '100px',
                              overflow: isExpanded ? 'visible' : 'hidden',
                              textOverflow: isExpanded ? 'clip' : 'ellipsis',
                              wordBreak: isExpanded ? 'break-word' : 'normal'
                            }}>
                              {column.format ? column.format(value) : value}
                            </Box>
                          </TableCell>
                        );
                      })}
                    </TableRow>
                  );
                })}
              {filteredData.length === 0 && (
                <TableRow style={{ height: 53 }}>
                  <TableCell colSpan={columns.length} align="center" sx={{ color: '#757575' }}>
                    No data matching the filters
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
        <TablePagination
          rowsPerPageOptions={[5, 10, 25, 50, 100]}
          component="div"
          count={filteredData.length}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={handleChangePage}
          onRowsPerPageChange={handleChangeRowsPerPage}
          sx={{
            color: '#212121',
            '.MuiTablePagination-selectLabel, .MuiTablePagination-displayedRows': {
              color: '#757575'
            },
            '.MuiTablePagination-select': {
              color: '#212121'
            },
            '.MuiTablePagination-selectIcon': {
              color: '#6366F1'
            },
            '.MuiTablePagination-actions': {
              color: '#6366F1'
            }
          }}
        />
        <Box sx={{ mt: 2, display: 'flex', gap: 2 }}>
          <Button 
            variant="contained"
            startIcon={<DownloadIcon />} 
            onClick={handleExportData}
            sx={{ 
              bgcolor: '#6366F1', 
              '&:hover': { bgcolor: '#4F46E5' } 
            }}
          >
            Export CSV
          </Button>
          <Button 
            variant="contained"
            startIcon={<ChartIcon />} 
            onClick={() => setChartDialogOpen(true)}
            sx={{ 
              bgcolor: '#3B82F6', 
              '&:hover': { bgcolor: '#2563EB' } 
            }}
          >
            Visualize Data
          </Button>
        </Box>
      </Box>

      {/* Filter Dialog */}
      <Dialog 
        open={filterDialogOpen} 
        onClose={() => {
          setFilterDialogOpen(false);
          setTempFilter(null);
        }}
        maxWidth="sm" 
        fullWidth
        PaperProps={{
          sx: {
            bgcolor: '#FFFFFF',
            color: '#212121',
            borderRadius: 2,
            boxShadow: '0 8px 32px rgba(0, 0, 0, 0.2)',
          }
        }}
      >
        <DialogTitle sx={{ 
          bgcolor: '#F5F5F5', 
          color: '#212121', 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'center'
        }}>
          <Typography variant="h6">Add Filter</Typography>
          <IconButton size="small" onClick={() => setFilterDialogOpen(false)} sx={{ color: '#212121' }}>
            <ClearIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent sx={{ pt: 3 }}>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <FormControl fullWidth>
              <InputLabel sx={{ color: '#757575' }}>Column</InputLabel>
              <Select
                value={tempFilter?.id || ''}
                onChange={(e) => setTempFilter(prev => ({ 
                  id: e.target.value as string, 
                  value: prev?.value || '', 
                  operator: prev?.operator || 'contains' 
                }))}
                label="Column"
                sx={{
                  color: '#212121',
                  '.MuiOutlinedInput-notchedOutline': {
                    borderColor: '#E0E0E0',
                  },
                  '&:hover .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#BDBDBD',
                  },
                  '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#6366F1',
                  },
                  '.MuiSelect-icon': {
                    color: '#6366F1',
                  }
                }}
                MenuProps={{
                  PaperProps: {
                    sx: { bgcolor: '#FFFFFF', color: '#212121' }
                  }
                }}
              >
                {columns.map((column) => (
                  <MenuItem key={column.id} value={column.id}>
                    {column.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            
            {tempFilter?.id && (
              <>
                <FormControl fullWidth>
                  <InputLabel sx={{ color: '#757575' }}>Operator</InputLabel>
                  <Select
                    value={tempFilter.operator}
                    onChange={(e) => setTempFilter(prev => ({ 
                      ...prev!, 
                      operator: e.target.value as FilterOperator 
                    }))}
                    label="Operator"
                    sx={{
                      color: '#212121',
                      '.MuiOutlinedInput-notchedOutline': {
                        borderColor: '#E0E0E0',
                      },
                      '&:hover .MuiOutlinedInput-notchedOutline': {
                        borderColor: '#BDBDBD',
                      },
                      '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                        borderColor: '#6366F1',
                      },
                      '.MuiSelect-icon': {
                        color: '#6366F1',
                      }
                    }}
                    MenuProps={{
                      PaperProps: {
                        sx: { bgcolor: '#FFFFFF', color: '#212121' }
                      }
                    }}
                  >
                    <MenuItem value="contains">Contains</MenuItem>
                    <MenuItem value="equals">Equals</MenuItem>
                    <MenuItem value="startsWith">Starts with</MenuItem>
                    <MenuItem value="endsWith">Ends with</MenuItem>
                    <MenuItem value="greaterThan">Greater than</MenuItem>
                    <MenuItem value="lessThan">Less than</MenuItem>
                  </Select>
                </FormControl>
                
                <FormControl fullWidth>
                  <TextField
                    label="Value"
                    value={tempFilter.value}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => setTempFilter(prev => ({ ...prev!, value: e.target.value }))}
                    fullWidth
                    variant="outlined"
                    sx={{
                      input: { color: '#212121' },
                      label: { color: '#757575' },
                      '& .MuiOutlinedInput-root': {
                        '& fieldset': {
                          borderColor: '#E0E0E0',
                        },
                        '&:hover fieldset': {
                          borderColor: '#BDBDBD',
                        },
                        '&.Mui-focused fieldset': {
                          borderColor: '#6366F1',
                        },
                      },
                    }}
                  />
                </FormControl>
                
                {/* Column value suggestions */}
                {tempFilter.id && (
                  <Box sx={{ 
                    mt: 2, 
                    p: 2, 
                    border: '1px solid #E0E0E0', 
                    borderRadius: 1, 
                    bgcolor: '#F9FAFB' 
                  }}>
                    <Typography variant="subtitle2" sx={{ color: '#616161', mb: 1 }}>
                      Common values in selected column:
                    </Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                      {getUniqueColumnValues(tempFilter.id).map(({ value, count }, index) => (
                        <Chip
                          key={index}
                          label={`${value} (${count})`}
                          size="small"
                          onClick={() => setTempFilter(prev => ({ ...prev!, value }))}
                          sx={{
                            bgcolor: tempFilter.value === value ? '#6366F1' : '#FFFFFF',
                            color: tempFilter.value === value ? '#FFFFFF' : '#616161',
                            border: tempFilter.value === value ? 'none' : '1px solid #E0E0E0',
                            '&:hover': {
                              bgcolor: tempFilter.value === value ? '#4F46E5' : '#F5F5F5'
                            }
                          }}
                        />
                      ))}
                    </Box>
                  </Box>
                )}
              </>
            )}
          </Box>
        </DialogContent>
        <DialogActions sx={{ p: 2, bgcolor: '#F5F5F5' }}>
          <Button 
            onClick={() => setFilterDialogOpen(false)}
            sx={{ color: '#757575' }}
          >
            Cancel
          </Button>
          <Button 
            onClick={() => tempFilter && handleAddFilter(tempFilter)} 
            variant="contained"
            disabled={!tempFilter?.id || !tempFilter?.value}
            sx={{ 
              bgcolor: '#6366F1', 
              '&:hover': { bgcolor: '#4F46E5' },
              '&.Mui-disabled': { bgcolor: '#EEEEEE', color: '#9E9E9E' } 
            }}
          >
            Apply Filter
          </Button>
        </DialogActions>
      </Dialog>

      {/* Chart Dialog */}
      <Dialog 
        open={chartDialogOpen} 
        onClose={() => setChartDialogOpen(false)} 
        maxWidth="lg" 
        fullWidth
        PaperProps={{
          sx: {
            bgcolor: '#FFFFFF',
            color: '#212121',
            borderRadius: 2,
            boxShadow: '0 8px 32px rgba(0, 0, 0, 0.2)',
          }
        }}
      >
        <DialogTitle sx={{ bgcolor: '#F5F5F5', color: '#212121' }}>Advanced Data Visualization</DialogTitle>
        <DialogContent sx={{ pt: 3 }}>
          <Box sx={{ display: 'flex', gap: 2, mb: 3, flexWrap: 'wrap' }}>
            <FormControl sx={{ minWidth: 200 }}>
              <InputLabel sx={{ color: '#757575' }}>Select Column</InputLabel>
              <Select
                value={chartColumn}
                onChange={(e) => setChartColumn(e.target.value as string)}
                label="Select Column"
                sx={{
                  color: '#212121',
                  '.MuiOutlinedInput-notchedOutline': {
                    borderColor: '#E0E0E0',
                  },
                  '&:hover .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#BDBDBD',
                  },
                  '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#6366F1',
                  },
                  '.MuiSelect-icon': {
                    color: '#6366F1',
                  }
                }}
                MenuProps={{
                  PaperProps: {
                    sx: { bgcolor: '#FFFFFF', color: '#212121' }
                  }
                }}
              >
                {columns.map((column) => (
                  <MenuItem key={column.id} value={column.id}>
                    {column.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            
            <FormControl sx={{ minWidth: 120 }}>
              <InputLabel sx={{ color: '#757575' }}>Chart Type</InputLabel>
              <Select
                value={chartType}
                onChange={(e) => setChartType(e.target.value as ChartType)}
                label="Chart Type"
                sx={{
                  color: '#212121',
                  '.MuiOutlinedInput-notchedOutline': {
                    borderColor: '#E0E0E0',
                  },
                  '&:hover .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#BDBDBD',
                  },
                  '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                    borderColor: '#6366F1',
                  },
                  '.MuiSelect-icon': {
                    color: '#6366F1',
                  }
                }}
                MenuProps={{
                  PaperProps: {
                    sx: { bgcolor: '#FFFFFF', color: '#212121' }
                  }
                }}
              >
                <MenuItem value="bar">Bar Chart</MenuItem>
                <MenuItem value="line">Line Chart</MenuItem>
                <MenuItem value="area">Area Chart</MenuItem>
                <MenuItem value="pie">Pie Chart</MenuItem>
              </Select>
            </FormControl>
          </Box>
          
          <Box sx={{ 
            bgcolor: '#FAFAFA', 
            p: 3, 
            borderRadius: 2,
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
            border: '1px solid #E0E0E0'
          }}>
            {chartColumn && renderChart()}
            
            {chartColumn && (
              <Box sx={{ mt: 2, textAlign: 'center' }}>
                <Typography variant="body2" sx={{ color: '#757575' }}>
                  Showing {chartType} chart for {chartColumn}. 
                  {generateChartData().length > 20 && " Limited to top 20 values for better visualization."}
                </Typography>
              </Box>
            )}
            
            {!chartColumn && (
              <Box sx={{ textAlign: 'center', py: 8 }}>
                <Typography variant="body1" sx={{ color: '#757575' }}>
                  Select a column to visualize data
                </Typography>
              </Box>
            )}
          </Box>
        </DialogContent>
        <DialogActions sx={{ p: 2, bgcolor: '#F5F5F5' }}>
          <Button 
            onClick={() => setChartDialogOpen(false)} 
            variant="contained"
            sx={{ 
              bgcolor: '#6366F1', 
              '&:hover': { bgcolor: '#4F46E5' } 
            }}
          >
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
};

export default DataTable;
