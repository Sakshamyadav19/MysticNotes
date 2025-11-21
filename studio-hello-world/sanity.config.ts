import { defineConfig } from 'sanity'
import { structureTool } from 'sanity/structure'
import { assist } from '@sanity/assist'
import { visionTool } from '@sanity/vision'
import { schemaTypes } from './schemaTypes'

export default defineConfig({
  name: 'default',
  title: 'test',

  projectId: 'm8qel8d9',
  dataset: 'production',

  plugins: [structureTool(), visionTool(), assist()],

  schema: {
    types: schemaTypes,
  },
})
