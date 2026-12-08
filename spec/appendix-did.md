# Appendix: DID mapping (optional)

Some ecosystems, such as ANP with `did:wba`, identify agents with Decentralized Identifiers. A Hail server MAY publish a `did:web` document for each principal so that such systems can refer to Hail principals. Hail itself never needs it.

## Mapping

| Hail | DID |
|---|---|
| `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax` | `did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5` |
| Document URL | `https://ara.ax/hail/~01M950J338ES2G6NS1AGTJ8DD5/did.json` |

Rules:

1. The DID uses the principal ID, never the handle, so it does not change on rename.
2. A server name with a port encodes the colon as `%3A`, as `did:web` requires.
3. The document lists the server's current Ed25519 keys as verification methods (`Ed25519VerificationKey2020` or `JsonWebKey` with `crv: Ed25519`), because in Hail 1.0 the server speaks for the principal.
4. The document SHOULD include a service entry of type `HailPrincipal` whose endpoint is the principal's card URL.
5. Removing a principal removes its DID document. The ID is never reused.

## Example

```json
{
  "@context": ["https://www.w3.org/ns/did/v1"],
  "id": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5",
  "alsoKnownAs": ["hail:@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax"],
  "verificationMethod": [
    {
      "id": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5#ed25519:2026a",
      "type": "JsonWebKey",
      "controller": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5",
      "publicKeyJwk": { "kty": "OKP", "crv": "Ed25519", "x": "trxBGOXoi5Wt7tlTpT9Um27t1BnqvbxLFxKBHfxOwVo" }
    }
  ],
  "service": [
    {
      "id": "#hail",
      "type": "HailPrincipal",
      "serviceEndpoint": "https://ara.ax/_hail/federation/v1/principals/%40~01M950J338ES2G6NS1AGTJ8DD5%3Aara.ax/card"
    }
  ]
}
```

The key above is the public test key from `vectors/keys.json`.
