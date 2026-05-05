import React, { useState, useEffect, useRef, useContext } from 'react';
import { Link } from 'react-router-dom';


const assetTypes = ['stocks', 'etfs', 'indices', 'cryptocurrencies'];

const Search = ({ onSelect }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredAssets, setFilteredAssets] = useState([]);
  const searchRef = useRef(null);

  // Load assets based on active asset type
  useEffect(() => {
    setAssetType(assetType);
  }, [assetType, setAssetType]);

  // Filter assets based on the search term
  useEffect(() => {
    if (searchTerm) {
      const filtered = allAssets
        .filter((asset) =>
          asset.symbol.toLowerCase().includes(searchTerm.toLowerCase()) ||
          asset.name.toLowerCase().includes(searchTerm.toLowerCase())
        )
        .slice(0, 5);

      setFilteredAssets(filtered);
    } else {
      setFilteredAssets([]);
    }
  }, [searchTerm, allAssets]);

  const handleSelect = (asset) => {
    onSelect(asset);
    setSearchTerm('');
    setFilteredAssets([]);
  };

  const highlightMatch = (text) => {
    const parts = text.split(new RegExp(`(${searchTerm})`, 'gi'));
    return parts.map((part, index) =>
      part.toLowerCase() === searchTerm.toLowerCase() ? (
        <span key={index} className="highlight">
          {part}
        </span>
      ) : (
        part
      )
    );
  };

  return (
    <div className="search" ref={searchRef}>
      {/* Asset Type Tabs */}
      <div className="search__tabs">
        {assetTypes.map((type) => (
          <Link
            key={type}
            to="#"
            className={`search__tab ${type === assetType ? 'active' : ''}`}
            onClick={() => setAssetType(type)}
          >
            {type.charAt(0).toUpperCase() + type.slice(1)}
          </Link>
        ))}
      </div>

      {/* Search Input */}
      <input
        type="text"
        className="search__input"
        placeholder={`Search ${assetType}...`}
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
      />

      {/* Dropdown for Filtered Results */}
      {filteredAssets.length > 0 && (
        <ul className="search__dropdown">
          {filteredAssets.map((asset) => (
            <li
              key={asset.symbol}
              className="search__dropdown-item"
              onClick={() => handleSelect(asset)}
            >
              <strong>{highlightMatch(asset.symbol)}</strong> - {highlightMatch(asset.name)}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default Search;
