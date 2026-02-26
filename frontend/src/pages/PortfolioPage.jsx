import { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Grid,
  Card,
  CardMedia,
  CardContent,
  CardActions,
  Button,
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Skeleton,
} from '@mui/material';
import { Link } from 'react-router-dom';
import { portfolioAPI } from '../api/apiClient';
import FavoriteIcon from '@mui/icons-material/Favorite';
import VisibilityIcon from '@mui/icons-material/Visibility';

const CATEGORIES = [
  { value: 'all', label: 'Все категории' },
  { value: 'portrait', label: 'Портрет' },
  { value: 'wedding', label: 'Свадьба' },
  { value: 'event', label: 'Мероприятие' },
  { value: 'landscape', label: 'Пейзаж' },
  { value: 'fashion', label: 'Fashion' },
  { value: 'commercial', label: 'Коммерция' },
  { value: 'other', label: 'Другое' },
];

const PortfolioPage = () => {
  const [photos, setPhotos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState('all');

  useEffect(() => {
    loadPhotos();
  }, [category]);

  const loadPhotos = async () => {
    setLoading(true);
    try {
      const params = { is_public: true, limit: 50 };
      if (category !== 'all') {
        params.category = category;
      }
      const response = await portfolioAPI.getPhotos(params);
      setPhotos(response.data.photos);
    } catch (error) {
      console.error('Ошибка загрузки фото:', error);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryColor = (cat) => {
    const colors = {
      portrait: 'primary',
      wedding: 'secondary',
      event: 'success',
      landscape: 'info',
      fashion: 'warning',
      commercial: 'error',
      other: 'default',
    };
    return colors[cat] || 'default';
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h3" align="center" gutterBottom>
        Портфолио
      </Typography>
      <Typography variant="h6" align="center" color="text.secondary" paragraph sx={{ mb: 4 }}>
        Мои лучшие работы
      </Typography>

      {/* Фильтр по категориям */}
      <Box sx={{ mb: 4, display: 'flex', justifyContent: 'center' }}>
        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Категория</InputLabel>
          <Select
            value={category}
            label="Категория"
            onChange={(e) => setCategory(e.target.value)}
          >
            {CATEGORIES.map((cat) => (
              <MenuItem key={cat.value} value={cat.value}>
                {cat.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>

      {/* Сетка фотографий */}
      <Grid container spacing={3}>
        {loading
          ? Array.from({ length: 6 }).map((_, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <Skeleton variant="rectangular" height={300} />
              </Grid>
            ))
          : photos.map((photo) => (
              <Grid item xs={12} sm={6} md={4} key={photo.id}>
                <Card className="photo-card" sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                  <CardMedia
                    component="img"
                    height="250"
                    image={photo.file_path || '/placeholder.jpg'}
                    alt={photo.title}
                    sx={{ objectFit: 'cover' }}
                  />
                  <CardContent sx={{ flexGrow: 1 }}>
                    <Typography variant="h6" gutterBottom noWrap>
                      {photo.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" paragraph>
                      {photo.description}
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1 }}>
                      <Chip
                        label={photo.category}
                        size="small"
                        color={getCategoryColor(photo.category)}
                      />
                    </Box>
                    <Box sx={{ display: 'flex', gap: 2, color: 'text.secondary' }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        <VisibilityIcon fontSize="small" />
                        <Typography variant="caption">{photo.views_count}</Typography>
                      </Box>
                    </Box>
                  </CardContent>
                  <CardActions>
                    <Button size="small" component={Link} to={`/albums/${photo.id}`}>
                      Подробнее
                    </Button>
                  </CardActions>
                </Card>
              </Grid>
            ))}
      </Grid>

      {!loading && photos.length === 0 && (
        <Typography align="center" color="text.secondary" sx={{ py: 8 }}>
          Фотографии не найдены
        </Typography>
      )}
    </Container>
  );
};

export default PortfolioPage;
