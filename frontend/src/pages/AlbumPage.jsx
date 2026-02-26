import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import {
  Container,
  Typography,
  Box,
  Grid,
  Card,
  CardMedia,
  CardContent,
  Button,
  Chip,
  Skeleton,
  Divider,
} from '@mui/material';
import { portfolioAPI } from '../api/apiClient';
import DownloadIcon from '@mui/icons-material/Download';
import ShareIcon from '@mui/icons-material/Share';

const AlbumPage = () => {
  const { id } = useParams();
  const [album, setAlbum] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAlbum();
  }, [id]);

  const loadAlbum = async () => {
    setLoading(true);
    try {
      const response = await portfolioAPI.getAlbum(id);
      setAlbum(response.data);
    } catch (error) {
      console.error('Ошибка загрузки альбома:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Skeleton variant="text" width="60%" height={60} sx={{ mb: 2 }} />
        <Skeleton variant="text" width="40%" height={40} />
        <Grid container spacing={3} sx={{ mt: 4 }}>
          {Array.from({ length: 6 }).map((_, index) => (
            <Grid item xs={12} sm={6} md={4} key={index}>
              <Skeleton variant="rectangular" height={300} />
            </Grid>
          ))}
        </Grid>
      </Container>
    );
  }

  if (!album) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Typography align="center" color="text.secondary">
          Альбом не найден
        </Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      {/* Заголовок альбома */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" gutterBottom>
          {album.title}
        </Typography>
        <Typography variant="h6" color="text.secondary" paragraph>
          {album.description}
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
          <Chip label={`Категория: ${album.category}`} />
          <Chip label={`Фотографий: ${album.photos_count}`} />
          {album.is_public ? (
            <Chip label="Публичный" color="success" variant="outlined" />
          ) : (
            <Chip label="Приватный" color="warning" variant="outlined" />
          )}
        </Box>
        <Divider />
      </Box>

      {/* Фотографии */}
      <Grid container spacing={3}>
        {album.photos_list && album.photos_list.length > 0 ? (
          album.photos_list.map((photo) => (
            <Grid item xs={12} sm={6} md={4} key={photo.id}>
              <Card sx={{ height: '100%' }}>
                <CardMedia
                  component="img"
                  height="280"
                  image={photo.file_path || '/placeholder.jpg'}
                  alt={photo.title}
                  sx={{ objectFit: 'cover' }}
                />
                <CardContent>
                  <Typography variant="subtitle1" gutterBottom>
                    {photo.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" noWrap>
                    {photo.description}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))
        ) : (
          <Grid item xs={12}>
            <Typography align="center" color="text.secondary" sx={{ py: 8 }}>
              В этом альбоме пока нет фотографий
            </Typography>
          </Grid>
        )}
      </Grid>

      {/* Действия */}
      <Box sx={{ mt: 4, display: 'flex', gap: 2, justifyContent: 'center' }}>
        <Button variant="outlined" startIcon={<ShareIcon />}>
          Поделиться
        </Button>
        <Button variant="contained" startIcon={<DownloadIcon />}>
          Скачать все
        </Button>
      </Box>
    </Container>
  );
};

export default AlbumPage;
