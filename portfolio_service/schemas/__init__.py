"""
Schemas package for Portfolio Service
"""
from portfolio_service.schemas.photo import (
    PhotoUploadRequest,
    PhotoUpdateRequest,
    AlbumCreateRequest,
    AlbumUpdateRequest,
    AddPhotoToAlbumRequest,
    GrantAlbumAccessRequest,
    PhotoResponse,
    PhotoUploadResponse,
    AlbumResponse,
    AlbumWithPhotosResponse,
    AlbumAccessResponse,
    MessageResponse,
    PhotosListResponse,
    AlbumsListResponse
)

__all__ = [
    "PhotoUploadRequest",
    "PhotoUpdateRequest",
    "AlbumCreateRequest",
    "AlbumUpdateRequest",
    "AddPhotoToAlbumRequest",
    "GrantAlbumAccessRequest",
    "PhotoResponse",
    "PhotoUploadResponse",
    "AlbumResponse",
    "AlbumWithPhotosResponse",
    "AlbumAccessResponse",
    "MessageResponse",
    "PhotosListResponse",
    "AlbumsListResponse"
]
